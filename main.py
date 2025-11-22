from agents.data_agent import DataCollectionAgent
from agents.analysis_agent import AnalysisAgent
from agents.generation_agent import GenerationAgent

def run_pipeline():
    # Step 1: Collect Data
    collector = DataCollectionAgent()
    ads_data_path = collector.collect_ads(["AG1", "IM8", "Loop"])

    # Step 2: Analyze patterns
    analyst = AnalysisAgent()
    patterns_path = analyst.analyze_ads(ads_data_path)

    # Step 3: Generate Ads for Ventamin
    generator = GenerationAgent()
    generator.create_ads(patterns_path)

if __name__ == "__main__":
    run_pipeline()
