import falcon
import json
import requests
from html import escape
from pathlib import Path

TEMPLATE_PATH = Path(__file__).parent / "templates" / "terminal.html"

class ClusterResource:
    def on_get(self, req, resp):
        """Handle GET /paas/k8s/v1/cluster terminal"""
        # read from kubeconfig file for requested userid/clusterid
        payload = {
            "kubeConfig": "BASE64Encoded KubeConfig",
            "name": "My Awesome Console"
        }

        # default error result
        result = {
            "success": False,
            "load_url": None,
            "error": None
        }

        response = requests.post(
            # running webkubectl engine
            "http://localhost:8080/api/kube-config",
            json=payload,
        )

        if response.ok:
            print("Success:", response.json())
            data = response.json()
            token = data.get("token")  # <-- extract token from response JSON

            if token:
                result["success"] = True
                result["load_url"] = f"http://localhost:8080/terminal/?token={token}"
            else:
                result["error"] = "No token returned in response."
        else:
            print("Error:", response.status_code, response.text)
            result["error"] = f"API error {response.status_code}: {response.text}"
        
        resp.text = json.dumps(result)
        resp.status = falcon.HTTP_200
        resp.content_type = "application/json"

class WebResource:
    def on_get(self, req, resp):
        """GET /paas/k8s/v1/clientarea - Serve HTML page with embedded terminal"""

        # read from kubeconfig file for requested userid/clusterid
        payload = {
            "kubeConfig": "BASE64Encoded KubeConfig",
            "name": "My Awesome Console"
        }
        response = requests.post("http://localhost:8080/api/kube-config", json=payload)
        if not response.ok:
            resp.status = falcon.HTTP_500
            resp.text = "Failed to fetch token."
            return

        token = response.json().get("token")
        if not token:
            resp.status = falcon.HTTP_500
            resp.text = "No token returned from backend."
            return

        # it should fill from ClusterResource (/paas/k8s/v1/cluster)
        iframe_url = f"http://localhost:8080/terminal/?token={escape(token)}"

        # Load HTML template and insert URL
        html = TEMPLATE_PATH.read_text(encoding="utf-8").replace("{{TERMINAL_URL}}", iframe_url)

        resp.content_type = "text/html"
        resp.status = falcon.HTTP_200
        resp.text = html


# Create Falcon app
app = falcon.App()

# Add route
app.add_route("/paas/k8s/v1/cluster", ClusterResource())
app.add_route("/paas/k8s/v1/clientarea", WebResource())

