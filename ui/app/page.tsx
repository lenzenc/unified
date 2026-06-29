import SiteHeader from "@/components/landing/SiteHeader";
import Hero from "@/components/landing/Hero";
import TwoWaysIn from "@/components/landing/TwoWaysIn";
import WhyUnified from "@/components/landing/WhyUnified";
import PlatformGrid from "@/components/landing/PlatformGrid";
import StatsBand from "@/components/landing/StatsBand";
import Resources from "@/components/landing/Resources";
import CtaBanner from "@/components/landing/CtaBanner";
import SiteFooter from "@/components/landing/SiteFooter";

export default function HomePage() {
  return (
    <div style={{ background: "var(--white)" }}>
      <SiteHeader />
      <Hero />
      <TwoWaysIn />
      <WhyUnified />
      <PlatformGrid />
      <StatsBand />
      <Resources />
      <CtaBanner />
      <SiteFooter />
    </div>
  );
}
