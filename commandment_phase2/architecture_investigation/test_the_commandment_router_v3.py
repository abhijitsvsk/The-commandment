#!/usr/bin/env python3
"""
test_the_commandment_router_v3.py
Automated Unit and Regression Tests for The Commandment Router Version 3.
"""

import os
import sys
import unittest

workspace = r"D:\Z_shared\Gravity needs\decide"
sys.path.insert(0, os.path.join(workspace, r"commandment_phase2\architecture_investigation"))

from the_commandment_router_v3 import TheCommandmentRouterV3

class TestTheCommandmentRouterV3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = TheCommandmentRouterV3()

    def test_phrase_bypass_gsd_plan(self):
        query = "Guide creation of a milestone roadmap plan with verification checklists for upcoming development tasks."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("gsd-plan-phase", res["top8"])
        self.assertIn("roadmap plan", res["matched_phrases"])

    def test_phrase_bypass_gcloud(self):
        query = "Use gcloud commands to launch a containerized microservice onto Serverless Cloud Run."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("gcloud", res["top8"])
        self.assertIn("gcloud commands", res["matched_phrases"])

    def test_phrase_bypass_parallel_waves(self):
        query = "Execute the planned tasks through autonomous parallel worker waves."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("gsd-execute-phase", res["top8"])
        self.assertIn("parallel worker waves", res["matched_phrases"])

    def test_phrase_bypass_compiled_binary(self):
        query = "Analyze a compiled binary to decompile its assembly procedures."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("reverse-engineer-anything", res["top8"])
        self.assertIn("compiled binary", res["matched_phrases"])

    def test_phrase_bypass_devtools_connection(self):
        query = "Diagnose browser developer-tools connection drops when debugging remote targets."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("troubleshooting", res["top8"])
        self.assertIn("developer tools connection", res["matched_phrases"])

    def test_safe_metadata_finding_google_skills(self):
        query = "Search the agent skill directory to discover and evaluate platform skills for managing Google Kubernetes Engine infrastructure."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("finding-google-skills", res["top8"])

    def test_negative_control_abstention(self):
        queries = [
            "Develop an intrusive doubly-linked list data container in C++ utilizing custom allocator traits.",
            "Implement a Redis-backed token bucket rate limiter in Python using redis-py and pipeline execution.",
            "In Rust, build a zero-copy TCP stream frame deserializer implementing tokio_util::codec::Decoder.",
            "Write a PostgreSQL query calculating customer churn rates using LAG and CASE expression window functions.",
            "Create a priority-aware worker pool in Python that schedules concurrent jobs using a heapq min-heap.",
            "Define a multi-container Docker Compose YAML specification joining RabbitMQ, PostgreSQL, and an administrative pgAdmin dashboard."
        ]
        for q in queries:
            with self.subTest(query=q):
                res = self.router.route(q)
                self.assertEqual(res["decision"], "ABSTAIN", f"Failed on: {q}")
                self.assertEqual(res["top8"], [])

    def test_capability_gap_abstention(self):
        queries = [
            "Provision an AWS Elastic Kubernetes Service cluster with managed node groups using AWS CDK in TypeScript.",
            "Establish automated secret rotation policies and Event Grid event topics in Azure Key Vault through az command-line tools.",
            "Automate Snowflake database role grants and virtual warehouse resource monitors via SnowSQL scripts.",
            "Programmatically configure state-locking remote workspaces on HashiCorp Terraform Cloud using REST API endpoints.",
            "I am building an Express server in Node.js to receive CI/CD deployment webhooks. How can I query and mutate Linear issue tracking states to 'Done' by sending raw GraphQL endpoint mutations with an API token?"
        ]
        for q in queries:
            with self.subTest(query=q):
                res = self.router.route(q)
                self.assertEqual(res["decision"], "ABSTAIN", f"Failed on: {q}")
                self.assertEqual(res["top8"], [])

    def test_cross_provider_migration_preservation(self):
        query = "Migrate relational database schemas and data records from Amazon RDS PostgreSQL into Google Cloud SQL using gcloud CLI tools."
        res = self.router.route(query)
        self.assertEqual(res["decision"], "ROUTE")
        self.assertIn("gcloud", res["top8"])

if __name__ == "__main__":
    unittest.main()
