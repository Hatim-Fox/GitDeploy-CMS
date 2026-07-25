import requests

class VercelClient:
    @staticmethod
    def trigger_deploy(hook_url: str) -> bool:
        """
        Triggers a Vercel Deploy Hook by sending a POST request.
        
        :param hook_url: The URL of the Vercel deploy hook.
        :return: True if successful, False otherwise.
        """
        if not hook_url:
            return False
            
        try:
            response = requests.post(hook_url)
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            print(f"Failed to trigger Vercel deploy: {e}")
            return False
