import Link from "@/components/Link";
import { workProfile, type WorkflowProblem } from "@/lib/workflow-core";
import styles from "@/components/WorkStyles.module.css";

/** The general contribution workspace is separate from the native Lean checker. */
export default function WorkActions({ problem, compact = false }: { problem: WorkflowProblem; compact?: boolean }) {
  const profile = workProfile(problem);
  const task = profile.tasks.find((candidate) => candidate.id === profile.defaultTrack)!;
  const href = `/work/${encodeURIComponent(problem.id)}?track=${task.id}`;
  return <section className="panel" aria-label="Academic work workspace" style={{ margin: "20px 0" }}>
    <h2 className={styles.sectionTitle}>{compact ? "Contribute research, evidence or a formalization" : "Work on this record"}</h2>
    <p className={styles.muted} style={{ margin: "0 0 14px", maxWidth: "80ch" }}>
      {compact ? "Use a scoped contribution for research progress, a specification, a reproduction, or a review of the evidence."
        : <>Suggested starting point: <strong>{task.label.toLowerCase()}</strong>. {task.goal}</>}
    </p>
    <div className={styles.actions}>
      <Link className={`btn${compact ? "" : " primary"}`} href={href}>Open work workspace →</Link>
      {!compact && <a className="btn" href={`/work/${encodeURIComponent(problem.id)}/agent.txt?track=${task.id}`}>Read the agent brief</a>}
    </div>
    <p className={styles.small} style={{ marginBottom: 0 }}>
      Choose a task, coordinate work, and submit a report with evidence for review. Contributions retain their stated scope and review status.
    </p>
  </section>;
}
