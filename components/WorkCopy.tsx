"use client";

import { useState } from "react";
import styles from "@/components/WorkStyles.module.css";

export default function WorkCopy({ text, label = "Copy prompt" }: { text: string; label?: string }) {
  const [message, setMessage] = useState("");
  const [copying, setCopying] = useState(false);
  async function copy() {
    setCopying(true);
    try {
      if (!navigator.clipboard?.writeText) throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(text);
      setMessage("Copied to clipboard.");
    } catch {
      setMessage("Clipboard access is unavailable. Select and copy the text above.");
    } finally { setCopying(false); }
  }
  return <div>
    <div className={styles.copy}>
      <code>{text}</code>
      <button className="btn" type="button" onClick={copy} disabled={copying}>{copying ? "Copying…" : label}</button>
    </div>
    <p role="status" className={styles.small} style={{ margin: "6px 0", minHeight: "1.4em" }}>{message}</p>
  </div>;
}
