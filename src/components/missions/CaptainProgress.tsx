export function CaptainProgress({ progress }: { progress: { level: number; xp: number; investigated: number; reviews: number; rationales: number } }) {
  const ranks = ["Deckhand", "Navigator", "Scout", "Treasure Hunter", "Quartermaster", "Master Navigator", "Captain"];
  const rank = ranks[Math.min(ranks.length - 1, progress.level - 1)];
  const next = Math.ceil((progress.xp + 1) / 250) * 250;
  return <section className="captain-progress"><div><span className="eyebrow">CAPTAIN PROGRESSION</span><h3>Level {progress.level} · {rank}</h3><p>Progress rewards investigation and evidence review, never profit or capital deployed.</p></div><div className="progress-track"><i style={{ width: `${Math.min(100, progress.xp / next * 100)}%` }} /><span>{progress.xp} / {next} XP</span></div><div className="progress-stats"><span><b>{progress.investigated}</b>Investigated</span><span><b>{progress.rationales}</b>Rationales</span><span><b>{progress.reviews}</b>Historical reviews</span></div></section>;
}
