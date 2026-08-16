import { AppShell } from "@/components/layout/AppShell";

export default function Settings() {
  return <AppShell title="Settings">
    <div className="content-page narrow">
      <div className="page-intro"><div><span className="eyebrow">PREFERENCES</span><h2>Chart your experience</h2></div></div>
      <div className="settings-panel">
        <label><span><b>Ambient animation</b><small>Subtle island movement and clouds</small></span><input type="checkbox" defaultChecked /></label>
        <label><span><b>Risk alerts</b><small>Show portfolio risk notifications</small></span><input type="checkbox" defaultChecked /></label>
        <label><span><b>Compact values</b><small>Abbreviate large portfolio figures</small></span><input type="checkbox" /></label>
      </div>
      <section className="asset-credits" aria-labelledby="asset-credits-title">
        <span className="eyebrow">WORLD CREDITS</span>
        <h3 id="asset-credits-title">Licensed expedition assets</h3>
        <p>Pirate ship by MatthewBlake, used under CC BY and optimized for Treasure Hunter.</p>
        <a href="https://sketchfab.com/3d-models/pirate-ship-58dc459da0f6454abcc2b9a13eb00954" target="_blank" rel="noreferrer">View original ship and license ↗</a>
        <p>Caribbean environment materials from Poly Haven, released under CC0.</p>
        <a href="https://polyhaven.com/license" target="_blank" rel="noreferrer">View Poly Haven license ↗</a>
      </section>
    </div>
  </AppShell>;
}
