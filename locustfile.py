"""Locust workload for the SIS 4 local practice target.

The host is deliberately fixed to loopback so this script cannot send load to
an external website by changing a command-line --host value.
"""

from locust import HttpUser, between, task


class PracticeUser(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(0.5, 1.5)

    @task(7)
    def list_items(self):
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        self.client.get("/items/42", name="GET /items/[id]")
