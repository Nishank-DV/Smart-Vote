import { Footer } from "../components/layout/Footer";
import { Navbar } from "../components/layout/Navbar";
import { ConceptSection } from "../features/home/ConceptSection";
import { FeatureGrid } from "../features/home/FeatureGrid";
import { HeroSection } from "../features/home/HeroSection";
import { MetricsPreview } from "../features/home/MetricsPreview";

export const HomePage = () => (
  <div>
    <Navbar />
    <HeroSection />
    <FeatureGrid />
    <ConceptSection />
    <MetricsPreview />
    <Footer />
  </div>
);
