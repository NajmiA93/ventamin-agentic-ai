import os

class DataCollectionAgent:
    def __init__(self):
        # In a full version, you could init Playwright here
        pass

    def collect_ads(self, competitors):
        """
        For the assignment, I assume ads are already exported
        into data/competitor_ads.csv from the Facebook Ad Library.
        This agent could be extended with Playwright automation.
        """
        csv_path = os.path.join("data", "competitor_ads.csv")
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"{csv_path} not found. Please create the CSV first.")
        print(f"[Data Agent] Using existing ads dataset → {csv_path}")
        return csv_path
