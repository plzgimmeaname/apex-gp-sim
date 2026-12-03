import type { Metadata } from "next";
import Link from "next/link";
import { withBasePath } from "@/lib/base-path";
import { LEAD, READ, SiteIntro, SitePage, SiteSection, TEXT_LINK } from "@/components/home/SitePage";
import { DOCS_CONTROLS_URL, DOCS_FAQ_URL, SITE_NAME, UPSTREAM_SITE_URL } from "@/lib/site";

// A written walk-through for a first lap. Every key and rule here is LibreCorsa's own (docs/CONTROLS.md, docs/DRIVING.md):
// this port adds the page, not the mechanics.
const DESCRIPTION = "How to drive your first laps in Apex GP Sim: starting a session, the controls, the racing line, braking and cornering, tyres, the pits and the 2026 aero.";

export const metadata: Metadata = {
  title: "Tutorial",
  description: DESCRIPTION,
  alternates: { canonical: "/tutorial" },
  openGraph: { type: "website", url: "/tutorial", siteName: SITE_NAME, title: `Tutorial | ${SITE_NAME}`, description: DESCRIPTION, locale: "en_US" },
  twitter: { card: "summary", title: `Tutorial | ${SITE_NAME}`, description: DESCRIPTION },
};

const KBD = "rounded border border-lc-keyline bg-lc-line/40 px-1.5 py-0.5 font-mono text-[13px] text-lc-chalk";
const K = ({ children }: { children: React.ReactNode }) => <kbd className={KBD}>{children}</kbd>;
const LIST = "lc-body m-0 flex max-w-[68ch] list-disc flex-col gap-2 pl-5 text-[16px] leading-[1.6]";

const KEYS: [string, string][] = [
  ["W or ↑ / S or ↓", "Throttle / brake"],
  ["A or ← / D or →", "Steer left / right"],
  ["E / Q", "Gear up / down (manual gearboxes)"],
  ["Space or Shift", "Boost (hold)"],
  ["R", "Show or hide the racing line"],
  ["C", "Change camera"],
  ["H", "Show or hide the HUD"],
  ["Backspace / L", "Restart the session / restart the lap"],
  ["T", "Instant replay"],
  ["P", "Autopilot"],
  ["\\", "Pit speed limiter"],
  ["X / Z", "Active aero / Overtake Mode (2026 cars)"],
  ["Esc", "Pause menu and Settings"],
];

export default function TutorialPage() {
  return (
    <SitePage>
      <SiteIntro title={`How to play ${SITE_NAME}`}>
        <p className={LEAD}>
          A first lap in about ten minutes: pick a car and circuit, learn the keys, follow the racing line, then learn to brake,
          turn and get on the power. {SITE_NAME} is a port of{" "}
          <a href={UPSTREAM_SITE_URL} className={TEXT_LINK} target="_blank" rel="noopener">
            LibreCorsa
          </a>
          , so everything below works the way the original does.
        </p>
      </SiteIntro>

      <SiteSection id="live" title="Learn by driving: the live tutorial">
        <p className={READ}>
          The quickest way to learn is in the game. The live tutorial runs on a real lap, gives you one lesson at a time,
          watches what you do and moves on when you have done it: throttle, steering, braking, the racing line, braking
          zones, apex and exit, track limits, tyres, gears, the pits and a clean lap. It tells you what is going wrong as it
          happens.
        </p>
        <p className={READ}>
          <a href={withBasePath("/play?tutorial=1&car=lc26&track=rwanda_official_short")} className={TEXT_LINK}>Start the live tutorial</a>, then choose <strong>Drive</strong>.
        </p>
      </SiteSection>

      <SiteSection id="start" title="1. Start a session">
        <ol className={LIST.replace("list-disc", "list-decimal")}>
          <li>Open the <Link href="/play" className={TEXT_LINK}>game</Link> and choose <strong>Drive</strong> from the title menu.</li>
          <li>Pick a car. The LC26 is a 2026 open-wheeler with active aero and a hybrid boost, the LC25 a 2025 car with DRS.</li>
          <li>Pick a circuit from the <Link href="/circuits" className={TEXT_LINK}>circuit list</Link>. For a first lap, take the <strong>Short layout</strong> of RISE Motordrome or a short loop such as Sachsenring Short.</li>
          <li>Choose a session. <strong>Hot lap</strong> on your own is the best place to learn: no traffic, and the lap resets when you want it to.</li>
          <li>Set the realism level to <strong>Casual</strong> to begin with: no tyre wear, and wet weather is half as harsh. Move up to Standard and Full as you get faster.</li>
        </ol>
      </SiteSection>

      <SiteSection id="controls" title="2. The controls">
        <p className={READ}>
          The default keyboard layout is below; gamepads, wheels and touch screens work too, and every binding can be changed in
          Settings (<K>Esc</K>, then Controls). See the full <a href={DOCS_CONTROLS_URL} className={TEXT_LINK} target="_blank" rel="noopener">controls guide</a>.
        </p>
        <dl className="m-0 flex max-w-[68ch] flex-col">
          {KEYS.map(([k, what]) => (
            <div key={k} className="grid grid-cols-[170px_minmax(0,1fr)] gap-x-5 border-t border-lc-line py-3 max-sm:grid-cols-1 max-sm:gap-y-1">
              <dt><K>{k}</K></dt>
              <dd className="lc-body m-0 text-[16px] text-lc-chalk">{what}</dd>
            </div>
          ))}
        </dl>
        <p className={READ}>
          On a keyboard, throttle and brake ramp up like pedals and steering turns only as far as the front tyres can grip, so
          ease the keys in rather than stamping on them. A gamepad or wheel gives you much finer control.
        </p>
      </SiteSection>

      <SiteSection id="line" title="3. Learn the circuit with the racing line">
        <p className={READ}>Press <K>R</K> to draw the racing line on the road. It changes colour with the speed it expects:</p>
        <ul className={LIST}>
          <li>Where it asks for less speed, lift and brake. Where it asks for more, get back on the throttle.</li>
          <li>Drive the first laps slowly, at about 70–80% of what you think is possible. Speed comes from being smooth, not from being brave.</li>
          <li>Learn one corner at a time. When you spin or go off, press <K>L</K> to restart the lap, and <K>T</K> to watch what happened.</li>
        </ul>
      </SiteSection>

      <SiteSection id="corners" title="4. Brake, turn, accelerate">
        <p className={READ}>Every corner is the same three jobs, done one after another:</p>
        <ol className={LIST.replace("list-disc", "list-decimal")}>
          <li><strong>Brake in a straight line</strong> before the corner, while the car is still pointing the right way. Tyres can brake or turn, and they are best when asked for one mostly at a time.</li>
          <li><strong>Turn in</strong> as you ease off the brake, aiming at the <em>apex</em>, the point on the inside of the corner where you pass closest to the edge.</li>
          <li><strong>Accelerate</strong> from the apex, opening the steering as the car straightens. Squeeze the throttle: too much, too early spins the rear wheels.</li>
        </ol>
        <p className={READ}>
          Use the whole road: start the corner wide, clip the inside, and let the car run back out to the edge. Kerbs on the
          inside are fine to use. Grass, gravel and anything else off the road are slower and can unsettle the car, and the
          walls are never fine.
        </p>
      </SiteSection>

      <SiteSection id="tyres" title="5. Tyres and grip">
        <ul className={LIST}>
          <li>Grip is the whole game. Tyres need heat to work and lose grip if they get too hot or worn, so a few warm-up corners matter, and so does not sliding the car.</li>
          <li>If the car slides, lift and unwind the steering instead of adding more. Brakes locking and wheels spinning both show on the HUD.</li>
          <li>In the rain the grip falls sharply, standing water can aquaplane the car, and the dry racing line turns slippery. Use the wet or intermediate tyres, brake earlier, and be gentler with the pedals.</li>
          <li>Off the racing line, rubber marbles reduce grip, so if you run wide, expect less of it.</li>
        </ul>
      </SiteSection>

      <SiteSection id="pits" title="6. The pit lane">
        <p className={READ}>
          Circuits with a pit lane let you change tyres and make setup changes in a stop. Slow down before the pit entry and
          use the pit speed limiter (<K>\</K>) in the lane to hold the limit. The garage and the MFD (<K>O</K>)
          change setups, tyres and other settings between and during sessions.
        </p>
      </SiteSection>

      <SiteSection id="aero" title="7. 2026 cars: active aero and Overtake Mode">
        <ul className={LIST}>
          <li>On the LC26, <K>X</K> switches between <strong>Z-Mode</strong>, high downforce for corners, and <strong>X-Mode</strong>, low drag for straights. Flaps open only on designated straights, and a HUD notice tells you when one is coming.</li>
          <li><K>Z</K> toggles <strong>Overtake Mode</strong> in a race: extra hybrid deployment to catch the car ahead, so save it for a straight.</li>
          <li>On the LC25, DRS opens the rear flap in marked zones, and in races only when you are within a second of the car ahead.</li>
        </ul>
      </SiteSection>

      <SiteSection id="practice" title="8. Practise and improve">
        <ul className={LIST}>
          <li>Run time trials to chase your best lap, and compare it with your ghost.</li>
          <li>Use <K>T</K> to review a lap, and the lap telemetry to see where you brake early or lift on the straights.</li>
          <li>Turn assists down as you get comfortable. They are in Settings under Driving.</li>
          <li>Race against the AI when you want a bit of pressure, and raise its difficulty gradually.</li>
          <li>Questions? There is an <a href={DOCS_FAQ_URL} className={TEXT_LINK} target="_blank" rel="noopener">FAQ</a>.</li>
        </ul>
        <p className={READ}>
          Ready? <Link href="/play" className={TEXT_LINK}>Start driving</Link>, or read more <Link href="/about" className={TEXT_LINK}>about this port</Link>.
        </p>
      </SiteSection>
    </SitePage>
  );
}
