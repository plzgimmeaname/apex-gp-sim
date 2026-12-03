import type { Metadata } from "next";
import { LEAD, SiteIntro, SitePage, SiteSection } from "@/components/home/SitePage";
import { SITE_NAME } from "@/lib/site";
import { LeaderboardClient } from "./LeaderboardClient";

const DESCRIPTION = "The fastest laps drivers have set on each circuit and car in Apex GP Sim.";

export const metadata: Metadata = {
  title: "Leaderboard",
  description: DESCRIPTION,
  alternates: { canonical: "/leaderboard" },
  openGraph: { type: "website", url: "/leaderboard", siteName: SITE_NAME, title: `Leaderboard | ${SITE_NAME}`, description: DESCRIPTION, locale: "en_US" },
  twitter: { card: "summary", title: `Leaderboard | ${SITE_NAME}`, description: DESCRIPTION },
};

export default function LeaderboardPage() {
  return (
    <SitePage>
      <SiteIntro title="Leaderboard">
        <p className={LEAD}>The best valid lap of each driver, per circuit and car. Drive a clean lap in the game and it goes up by itself.</p>
      </SiteIntro>
      <SiteSection id="board" title="Fastest laps">
        <LeaderboardClient />
      </SiteSection>
    </SitePage>
  );
}
