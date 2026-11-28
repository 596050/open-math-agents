#!/usr/bin/env python3
"""Build prize offers and problem records from auditable local snapshots.

Default mode is offline and deterministic. Refresh mode reads explicitly supplied
upstream source files; it neither executes their code nor downloads anything.
Prize availability, source-reported mathematical status and proof verification
remain distinct. Amounts are never converted or summed across currencies.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
CHECKED = '2026-11-28'
JSP_REVISION = 'f6ef7124a8569d2549c2614c6cf64e8da9b32d5e'
ERDOS_REVISION = '3d9fd1caec27bb400ff4a92a513a29965bd99695'
FOUNDATION = 'https://www.combinatoricsfoundation.org/erd%C5%91s-problems'
JSP_REPO = 'https://github.com/TheJustinSunPrize/awards'

# These are scoped manual mappings, not fuzzy title matches. Other apparent
# matches remain explicitly possible duplicates for statement-level review.
JSP_NATIVE = {
    'JSP-000001': 'wp-riemann-hypothesis',
    'JSP-000003': 'wp-birch-and-swinnerton-dyer-conjecture',
    'JSP-000004': 'wp-hodge-conjecture',
    'JSP-000006': 'ext-oqp-QF1',
    'JSP-000011': 'BealConjecture.beal_conjecture',
}
JSP_RELATED = {
    'JSP-000002': ['ComplexityTheory.P_ne_NP'],
    'JSP-000005': ['NavierStokes.navier_stokes_existence_and_smoothness_R3',
                   'NavierStokes.navier_stokes_existence_and_smoothness_periodic'],
}


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)+'\n', encoding='utf-8')


def http_urls(text: str) -> list[str]:
    return sorted(set(u.rstrip('.,;:)') for u in re.findall(r'https?://[^\s<>\[\]"\\]+', text)))


def refresh_jsp(source: Path, destination: Path):
    pilot = json.loads((source/'problems/mathdb-pilot.json').read_text())
    by_id = {r['jsp']:r for r in pilot['problems']}
    claims = {}
    for line in (source/'problems/mathdb-pilot.md').read_text().splitlines():
        if not line.startswith('| JSP-'):
            continue
        cols = [c.strip() for c in line.strip('|').split('|')]
        claims[cols[0]] = {'solution':cols[3], 'lean':cols[4], 'exposition':cols[5]}
    records=[]
    files=[]
    for path in sorted((source/'problems').glob('catalog-*.md')):
        text=path.read_text()
        relative=str(path.relative_to(source))
        files.append({'path':relative,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
        starts=list(re.finditer(r'^## (JSP-\d+) · (.+)$',text,re.M))
        for i, m in enumerate(starts):
            body=text[m.end(): starts[i+1].start() if i+1<len(starts) else len(text)]
            fields={}
            for line in body.splitlines():
                if not line.startswith('| '):
                    continue
                parts=[x.strip() for x in line.strip().strip('|').split('|')]
                if len(parts)>=2 and parts[0] not in fields:
                    fields[parts[0]]=' | '.join(parts[1:])
            status_match=re.match(r'(Open|Solved)\b', fields.get('Current status',''))
            entry={'sourceId':m[1], 'title':m[2].strip(), 'sourcePath':relative,
                   'sourceStatus':status_match[1] if status_match else 'unknown',
                   'area':fields.get('Mathematical area','Mathematics'),
                   'hasLeanProof':fields.get('Lean proof','').startswith('Yes'),
                   'eligibleClaim':fields.get('Eligible to claim',''),
                   'references':http_urls(body), 'reviewNotesPresent':'### Review notes' in body}
            # Do not copy problem descriptions or third-party theorem statements.
            if m[1] in by_id:
                p=by_id[m[1]]
                entry['pilot']={'workflow':p.get('workflow'), 'mathdb':{k:p.get('mathdb',{}).get(k) for k in ('id','url','status','checked_at')}, 'publicClaimStatus':claims.get(m[1],{})}
            records.append(entry)
    if len(records)!=1072 or len({r['sourceId'] for r in records})!=1072:
        raise ValueError('JSP snapshot no longer has the expected 1,072 unique records; review the importer.')
    payload={'repository':JSP_REPO,'revision':JSP_REVISION,'checkedAt':CHECKED,
             'licenceScopeNote':'LICENSE-CONTENT names several directories but omits problems/. Only factual metadata and source links are extracted; descriptions and formal statements are excluded.',
             'rollout':pilot.get('rollout',{}),'files':files,'records':records}
    destination.write_bytes(gzip.compress((json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode(),mtime=0))


def refresh_erdos(source: Path, destination: Path):
    import yaml  # Only snapshot refresh needs PyYAML; normal generation is stdlib-only.
    data=yaml.safe_load(source.read_text())
    rows=[]
    for row in data:
        if str(row.get('prize','')).strip() in ('','0','None','no'):
            continue
        rows.append({k:row[k] for k in ('number','prize','informal_status','formal_status','status','formalized','tags') if k in row})
    write_json(destination,{'repository':'https://github.com/teorth/erdosproblems','revision':ERDOS_REVISION,'license':'Apache-2.0','checkedAt':CHECKED,'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'records':rows})


def existing_records(root: Path):
    out={}
    for path in (root/'data/catalog.json',root/'data/extra.json'):
        for row in json.loads(path.read_text())['problems']:
            out[row['id']]=row
    for path in sorted((root/'data/imported').glob('*.jsonl.gz')):
        if path.name in ('jsp-awards.jsonl.gz','prize-problems.jsonl.gz'):
            continue
        for line in gzip.open(path,'rt',encoding='utf-8'):
            row=json.loads(line)
            out[row['id']]=row
    return out


def norm_title(text):
    return re.sub(r'[^a-z0-9]+','',unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode().lower())


def base_record(pid, source_id, source_key, label, url, title, revision):
    return {'id':pid,'sourceId':source_id,'sourceKey':source_key,'source':label,
            'sourceUrl':url,'sourceRepository':JSP_REPO if source_key=='jsp-awards' else '',
            'sourceRevision':revision,'title':title,'statement':'','statementFormat':'text',
            'recordType':'research-question','researchStatus':'unknown','sourceStatus':'unknown',
            'disciplines':['mathematics'],'fields':[],'tags':[],'authors':[],
            'references':[url], 'rights':{'license':'NOASSERTION','mode':'metadata-only','attribution':label},
            'verification':{'method':'external-review','state':'unverified','note':'Sponsor/source metadata was inspected; no mathematical solution or Lean proof was independently checked by this importer.'}}


def make_offer(ident,title,sponsor,ids,value,currency,display,rules,availability,evidence,conditions,notes):
    return {'id':ident,'title':title,'sponsor':sponsor,'problemIds':ids,
            'amount':{'value':value,'currency':currency,'scope':'per-problem','display':display},
            'availability':availability,
            'eligibility':{'scope':'unspecified','summary':'No geographical restriction was found in the inspected policy; individual eligibility remains subject to sponsor review.','evidenceUrls':[rules]},
            'deadline':None,'deadlineNote':'No fixed deadline stated in the inspected policy.',
            'conditions':conditions,'rulesUrl':rules,'evidenceUrls':evidence,'checkedAt':CHECKED,'notes':notes}


def write_collection(out, key, records, revision, urls, limitations, mappings=None, raw_count=None):
    records=sorted(records,key=lambda r:r['id'])
    if len(records)!=len({r['id'] for r in records}):
        raise ValueError('Duplicate IDs in '+key)
    payload=''.join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for r in records).encode()
    out.mkdir(parents=True,exist_ok=True)
    (out/(key+'.jsonl.gz')).write_bytes(gzip.compress(payload,mtime=0))
    manifest={'sourceKey':key,'source':('The Justin Sun Prize problem bank' if key=='jsp-awards' else 'Primary-source prize problems'),
              'sourceRepository':JSP_REPO if key=='jsp-awards' else '', 'revision':revision,
              'rawCount':raw_count if raw_count is not None else len(records),'importedCount':len(records),
              'licenses':sorted({r['rights']['license'] for r in records}),'limitations':limitations,'URLs':urls,
              'countsByType':dict(Counter(r['recordType'] for r in records)),
              'countsByStatus':dict(Counter(r['researchStatus'] for r in records)),
              'payloadSha256':hashlib.sha256(payload).hexdigest(),'deterministicGzipMtime':0,
              'existingProblemMappings':mappings or {}}
    if key == 'prize-problems':
        manifest['idPrefix'] = 'ext-prize-'
        manifest['recordRevisions'] = sorted({row['sourceRevision'] for row in records})
    write_json(out/(key+'.manifest.json'),manifest)
    return manifest


def build(root:Path, native_root:Path):
    snapshots=root/'catalogue/snapshots/prizes'
    curated=json.loads((snapshots/'curated.json').read_text())
    erdos=json.loads((snapshots/'erdos-prizes.json').read_text())
    jsp=json.loads(gzip.decompress((snapshots/'jsp-bank.metadata.json.gz').read_bytes()))
    existing=existing_records(native_root)
    offers=list(curated['offers'])
    problems=[]
    for item in curated['targets']:
        row=base_record(item['id'],item['id'].removeprefix('ext-prize-'),'prize-problems','Primary-source prize problems',item['sourceUrl'],item['title'],'primary-pages-'+CHECKED)
        row.update({k:item[k] for k in ('statement','disciplines','fields','recordType','researchStatus','sourceStatus','references')})
        row['rights']={'license':'NOASSERTION','mode':'summary','attribution':'Original catalogue summary; linked source materials retain their own rights.','changes':'Independently authored short factual summary, not copied source prose.'}
        row['tags']=['prize-associated']
        row['sourceMetadata']={'checkedAt':CHECKED,'leanConversion':item['leanConversion']}
        problems.append(row)

    # One reward per original Erdős problem. No multiplication by theorem variant.
    erdos_ids=defaultdict(list)
    for pid,row in existing.items():
        if row.get('erdos') is not None:
            erdos_ids[str(row['erdos'])].append(pid)
    for raw in erdos['records']:
        number=str(raw['number']); url='https://www.erdosproblems.com/'+number
        ids=sorted(erdos_ids[number])
        if not ids:
            pid='ext-prize-erdos-'+number
            row=base_record(pid,number,'prize-problems','Erdős Problems prize metadata',url,'Erdős Problem '+number,erdos['revision'])
            row['sourceRepository']=erdos['repository']
            row['sourceStatus']=raw.get('status',{}).get('state','unknown')
            row['fields']=raw.get('tags',[])
            row['rights']={'license':'Apache-2.0','mode':'metadata-only','attribution':'teorth/erdosproblems contributors; original Erdős Problems sources remain linked.','licenseUrl':erdos['repository']+'/blob/'+erdos['revision']+'/LICENSE'}
            row['sourceMetadata']={'erdos':int(number),'sourceStatuses':raw,'checkedAt':CHECKED,'leanConversion':{'readiness':'statement-required','compiled':False,'notes':'Consult the canonical source and any formal-conjectures statement; no informal problem text is copied here.'}}
            problems.append(row); ids=[pid]
        # An exact main declaration is preferred; part/variant links are retained
        # only when no single main target is represented in the legacy catalogue.
        canonical=f'Erdos{number}.erdos_{number}'
        if canonical in ids:
            ids=[canonical]
        amount=str(raw['prize']); m=re.fullmatch(r'([$£₹])([0-9]+)',amount)
        value=int(m[2]) if m else None
        currency={'$':'USD','£':'GBP','₹':'INR'}.get(m[1]) if m else None
        informal=raw.get('informal_status',{}).get('state','unknown')
        formal=raw.get('formal_status',{}).get('state','unknown')
        availability=('closed' if informal in {'proved','disproved','solved','independent'} else
                      'claimed' if formal=='Lean' else
                      'open' if informal in {'open','falsifiable','verifiable','decidable'} else 'unconfirmed')
        notes=[f"Source reports informal status {informal!r} and formal status {formal!r}; proof status is not payment status.",
               'Amount belongs to the original problem; linked substatements do not create separate prizes. Foundation payment is discretionary and may be shared or declined.',
               'AI-heavy contributions may receive a reduced human share under the current sponsor policy.']
        if availability=='closed':
            notes.append('Resolved according to the source database; no claim that the prize was paid.')
        offer=make_offer('erdos-'+number,'Erdős Problem '+number,'Combinatorics Foundation',ids,value,currency,amount,FOUNDATION,availability,
                         [FOUNDATION,url,erdos['repository']+'/blob/'+erdos['revision']+'/data/problems.yaml'],
                         ['Document the original offer in an Erdős publication and publish the first accepted solution in a reputable peer-reviewed mathematics journal.'],notes)
        offer['sourceMetadata']={'sourceKey':'erdos-prizes','sourceProblemId':number,'sourceRevision':erdos['revision'],'informalStatus':raw.get('informal_status'),'formalStatus':raw.get('formal_status'),'verificationLevel':'primary-source-metadata; sponsor has not confirmed a claim'}
        offers.append(offer)
        for row in problems:
            if row['id'] in ids:
                row['researchStatus']=('independent' if informal=='independent' else
                                       'solved' if informal in {'proved','disproved','solved'} else
                                       'claimed-solved' if formal=='Lean' else
                                       'open' if informal in {'open','falsifiable','verifiable','decidable'} else 'unknown')

    by_title=defaultdict(list)
    for pid,row in existing.items():
        by_title[norm_title(row['title'])].append(pid)
    mappings={}
    jsp_records=[]
    programme_ids={'pilot':[],'legacy':[]}
    for raw in jsp['records']:
        sid=raw['sourceId']; is_pilot='pilot' in raw
        if sid in JSP_NATIVE and JSP_NATIVE[sid] in existing:
            pid=JSP_NATIVE[sid]; mappings[sid]=pid
            programme_ids['pilot' if is_pilot else 'legacy'].append(pid)
            continue
        pid='ext-jsp-awards-'+sid
        url=JSP_REPO+'/blob/'+jsp['revision']+'/'+raw['sourcePath']+'#'+sid
        row=base_record(pid,sid,'jsp-awards','The Justin Sun Prize problem bank',url,raw['title'],jsp['revision'])
        row['sourceStatus']=raw['sourceStatus']
        row['researchStatus']='solved' if raw['sourceStatus']=='Solved' else 'claimed-solved' if raw['hasLeanProof'] else 'open' if raw['sourceStatus']=='Open' else 'unknown'
        if row['researchStatus']=='solved' and not raw['hasLeanProof']:
            row['recordType']='formalization-task'
        row['fields']=[raw['area']]
        if re.search(r'computer|complexity|algorithm|cryptograph|computation|coding',raw['area'],re.I):row['disciplines'].append('computer-science')
        if re.search(r'physic|quantum|fluid|navier|yang.mills',raw['area'],re.I):row['disciplines'].append('physics')
        row['references']=raw['references']
        row['tags']=['prize-associated','metadata-only','mathdb-pilot' if is_pilot else 'jsp-legacy']
        row['rights']['attribution']='The Justin Sun Prize contributors; source quotations and formal statements are not reproduced.'
        row['rights']['licenseUrl']=JSP_REPO+'/blob/'+jsp['revision']+'/LICENSE-CONTENT'
        row['rights']['notes']=jsp['licenceScopeNote']
        row['sourceMetadata']={
            'sourcePath':raw['sourcePath'],'checkedAt':CHECKED,'sourceClaimsLeanProof':raw['hasLeanProof'],
            'sourceEligibilityLabel':raw['eligibleClaim'],'reviewNotesPresent':raw['reviewNotesPresent'],
            'leanConversion':{'readiness':'existing-proof-reference' if raw['hasLeanProof'] else 'statement-required','compiled':False,'assessment':'source-reported','notes':'Follow the exact source statement and scope. A source Lean flag is not independently checked evidence.'},
            'prizeIds':['jsp-mathdb-pilot' if is_pilot else 'jsp-legacy-program'],
            'possibleDuplicateIds':sorted(by_title.get(norm_title(raw['title']),[]))[:20],
            'duplicateAssessment':'Title-only candidates require mathematical scope review and are not proof-equivalence assertions.'}
        if is_pilot:row['sourceMetadata']['pilot']=raw['pilot']
        if sid in JSP_RELATED:
            row['sourceMetadata']['relatedProblemIds']=JSP_RELATED[sid]
            row['sourceMetadata']['relationshipNote']='Related native formulations; source question includes alternative outcomes or domains. No equivalence or separate per-formulation award is asserted.'
        if raw['sourceStatus']=='Open' and raw['hasLeanProof']:
            row['sourceMetadata']['statusConflict']='Source retains Open while recording a Lean proof; normalized to claimed-solved, not independently verified solved.'
        jsp_records.append(row)
        programme_ids['pilot' if is_pilot else 'legacy'].append(pid)

    for mode, ident, title, rules in [('pilot','jsp-mathdb-pilot','Justin Sun Prize × MathDB pilot',JSP_REPO+'/blob/'+jsp['revision']+'/docs/award-process-mathdb.md'),('legacy','jsp-legacy-program','Justin Sun Prize legacy problem bank',JSP_REPO+'/blob/'+jsp['revision']+'/docs/award-process.md')]:
        offer=make_offer(ident,title,'The Justin Sun Prize',sorted(programme_ids[mode]),None,'USD',
            'Role-specific awards; amount requires sponsor confirmation',rules,'unconfirmed',
            [rules,'https://www.hejustinsun.com/prize/mathdb','https://www.hejustinsun.com/prize/participation'],
            ['A problem listing, Lean flag or merged PR does not establish award entitlement; verify contribution, authorship, priority and current category rules.'],
            ['Published award amounts and recipients require an actual sponsor decision; no amount is inferred from historical bounties.'])
        offer['amount']['scope']='variable'
        if mode=='pilot':
            offer['conditions'].append('Announced shares are Solution 50%, Lean 30%, Exposition 20%. Complete Lean verification gates payment; category and date conditions apply.')
            offer['notes'].extend(['The source register contains 50 selections. Sponsor page gives tier ceilings of USD 1,729, 5,040, 65,537 and 1,000,000; per-record tier assignment is not inferred.',
                                   'Public sponsor announcement coexists with repository rollout status prepared and null activation evidence. Automatic claim availability is therefore unconfirmed.'])
            offer['sourceMetadata']={'rollout':jsp['rollout'],'sourceRecords':len(programme_ids[mode])}
        offers.append(offer)

    # Explicit primary-source corrections are versioned separately from source claims.
    editorial_path = snapshots / 'editorial-updates.json'
    if editorial_path.exists():
        by_id = {offer['id']: offer for offer in offers}
        for correction in json.loads(editorial_path.read_text(encoding='utf8'))['offers']:
            if correction['id'] not in by_id:
                raise ValueError(f"Unknown editorial prize ID: {correction['id']}")
            offer = by_id[correction['id']]
            offer.update(correction['fields'])
            offer['evidenceUrls'] = sorted(set(offer['evidenceUrls'] + correction.get('appendEvidenceUrls', [])))

    for row in problems:
        row.setdefault('sourceMetadata',{})['prizeIds']=sorted(o['id'] for o in offers if row['id'] in o['problemIds'])
    if len(offers)!=len({o['id'] for o in offers}):raise ValueError('Duplicate offer IDs')
    if any(o['amount']['value'] is not None and o['amount']['value']<0 for o in offers):raise ValueError('Negative prize')
    for offer in offers:
        if not re.fullmatch(r'[a-z0-9-]+',offer['id']):raise ValueError('Unsafe prize ID')
    output=root/'data/imported'
    manifests=[write_collection(output,'prize-problems',problems,'primary-pages-'+CHECKED,
        sorted({u for o in curated['offers'] for u in o['evidenceUrls']} | {
            FOUNDATION, erdos['repository'],
            erdos['repository']+'/blob/'+erdos['revision']+'/data/problems.yaml'}),
        ['Short original summaries and primary-source factual metadata; this is not an exhaustive list of global prizes.',
         'Open, claimed, closed, paused and unconfirmed rewards are separate. Currency amounts are not converted or summed.',
         'Offer conditions are summaries; canonical sponsor terms control. No mathematical proof or prize claim was submitted.']),
        write_collection(output,'jsp-awards',jsp_records,jsp['revision'],[JSP_REPO,JSP_REPO+'/blob/'+jsp['revision']+'/LICENSE-CONTENT'],
        ['Metadata-only import because the content licence scope does not explicitly enumerate problems/. Statements are linked, not copied.',
         'Source-reported Open/Solved and Lean flags are not independent proof verification. Solved problems without Lean are formalization tasks.',
         'Title-only matches are possible-duplicate relations, not merged equivalences. Explicit existing mappings are recorded separately.',
         'Programme eligibility and payment remain unconfirmed per contribution; pilot activation metadata is prepared.'],mappings,raw_count=len(jsp['records']))]
    write_json(root/'catalogue/prizes.json',{'schemaVersion':'1.0.0','checkedAt':CHECKED,'offers':sorted(offers,key=lambda o:o['id'])})
    summary={'offers':len(offers),'offerAvailability':dict(Counter(o['availability'] for o in offers)),
             'newPrizeTargets':len(problems),'jspSourceRecords':len(jsp['records']),'jspImportedRecords':len(jsp_records),
             'jspMappedExisting':len(mappings),'erdosOriginalOffers':len(erdos['records']),
             'jspCountsByStatus':dict(Counter(r['researchStatus'] for r in jsp_records))}
    write_json(snapshots/'import-summary.json',summary)
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root',type=Path,default=ROOT)
    parser.add_argument('--native-root',type=Path)
    parser.add_argument('--refresh-jsp-from',type=Path)
    parser.add_argument('--refresh-erdos-from',type=Path)
    args=parser.parse_args()
    snapshots=args.repo_root/'catalogue/snapshots/prizes'
    snapshots.mkdir(parents=True,exist_ok=True)
    if args.refresh_jsp_from:refresh_jsp(args.refresh_jsp_from,snapshots/'jsp-bank.metadata.json.gz')
    if args.refresh_erdos_from:refresh_erdos(args.refresh_erdos_from,snapshots/'erdos-prizes.json')
    print(json.dumps(build(args.repo_root,args.native_root or args.repo_root),indent=2))


if __name__=='__main__':
    main()
