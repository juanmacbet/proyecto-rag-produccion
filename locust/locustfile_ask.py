from locust import HttpUser, task, between


class RAGUser(HttpUser):

    wait_time = between(30, 35)

    @task
    def ask_question(self):
        self.client.post(
            "/ask",
            json={
                "question": "Where does a cloud computing system store its critical data?"
            }
        )

