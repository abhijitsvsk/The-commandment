#!/usr/bin/env python3
"""
test_the_commandment_router_v4.py
Unit and Regression Test Suite for The Commandment Router v4.
Verifies determinism, accuracy, boundary conditions, abstention, and multi-skill recall.
"""

import unittest
import os
import sys

base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_dir)

from the_commandment_router_v4 import TheCommandmentRouterV4, tokenize

class TestTheCommandmentRouterV4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = TheCommandmentRouterV4()

    def test_determinism(self):
        """Verify identical queries yield strictly identical routing decisions and ranking orders."""
        query = "How do I optimize page load Largest Contentful Paint images?"
        res1 = self.router.route(query)
        res2 = self.router.route(query)
        self.assertEqual(res1["decision"], res2["decision"])
        self.assertEqual(res1["top8"], res2["top8"])
        self.assertEqual(res1["effective_score"], res2["effective_score"])

    def test_negative_control_abstention(self):
        """Verify standard developer and algorithmic queries without catalog intent abstain."""
        negative_queries = [
            "Implement custom LRU eviction mechanisms in Python utilizing doubly linked node sequences.",
            "Write a breadth-first search algorithm in TypeScript to find the shortest path in a grid graph.",
            "Demonstrate a lockless circular ring buffer implementation in C++20 utilizing atomic barriers.",
            "Write an SQLite query computing moving percentile aggregates via window framing over telemetry.",
            "Cherry-pick five consecutive git commits from an external topic branch into main.",
            "Write a Bash monitoring script that checks the disk usage percentage of the root filesystem.",
            "Can you help me design a custom reference-counted smart pointer in modern C++ similar to shared_ptr?"
        ]
        for q in negative_queries:
            res = self.router.route(q)
            self.assertEqual(res["decision"], "ABSTAIN", f"Expected ABSTAIN for negative control query: '{q}', got {res}")
            self.assertEqual(res["top8"], [])

    def test_capability_gap_abstention(self):
        """Verify unsupported platforms and non-matching frameworks trigger strict abstention."""
        gap_queries = [
            "Deploy an AWS Lambda function triggered by S3 notifications authored with AWS SAM CLI.",
            "Provision an Amazon EKS cluster with managed compute node pools and AWS IAM roles for service accounts.",
            "Write Azure Bicep modules to provision an Azure Container Apps environment with Dapr integration.",
            "Set up a Snowflake analytical warehouse ingestion pipeline utilizing Snowpipe streaming.",
            "Configure Datadog APM distributed tracing libraries for a Python web service.",
            "Develop custom Salesforce Apex classes and SOQL triggers to automate Lead qualification.",
            "Write a Pulumi Python program provisioning an AWS VPC with private subnets and NAT gateways.",
            "Set up Jenkins CI pipeline execution stages integrated with SonarQube quality criteria webhooks.",
            "Create an interactive physical simulation scene in Unreal Engine 5 utilizing C++ gameplay actors.",
            "Programmatically configure state-locking remote workspaces on HashiCorp Terraform Cloud.",
            "Debug memory leaks in a native embedded firmware C program running on an ARM Cortex-M micro-controller without OS."
        ]
        for q in gap_queries:
            res = self.router.route(q)
            self.assertEqual(res["decision"], "ABSTAIN", f"Expected ABSTAIN for capability gap query: '{q}', got {res}")
            self.assertEqual(res["top8"], [])

    def test_required_single_skill_routing(self):
        """Verify representative single-skill queries route to the exact expected skill."""
        cases = [
            ("Audit digital accessibility compliance across our frontend widgets, verifying aria-expanded toggles.", "a11y-debugging"),
            ("Create a Chromium extension popup interface utilizing Manifest V3 paired with background messaging.", "chrome-extensions"),
            ("Investigate why site Largest Contentful Paint latency spikes above 3.8 seconds.", "debug-optimize-lcp"),
            ("Take successive heap snapshots in our Node.js app to identify detached event listeners.", "memory-leak-debugging"),
            ("Troubleshoot 403 authorization failures caused by missing SameSite=None on iframe session cookies.", "cookie-debugging"),
            ("Automate Chrome DevTools MCP commands to record network requests and capture console logs.", "chrome-devtools"),
            ("Implement modern HTML dialog popovers with CSS anchor positioning specifications.", "modern-web-guidance"),
            ("Extract cell values from a shared sheet at docs.google.com/spreadsheets/d/abc, sum totals, and plot a chart.", "gsheets"),
            ("Establish Google Cloud Workload Identity Federation granting short-lived access tokens to GitHub Actions.", "google-cloud-recipe-auth"),
            ("Guide our team through establishing our introductory GCP project context, connecting billing, and shipping Cloud Run.", "google-cloud-recipe-onboarding"),
            ("Generate the precise gcloud storage CLI command to mirror local directories into Cloud Storage buckets.", "gcloud"),
            ("Retrieve GCP engineering docs to evaluate Cloud Spanner versus AlloyDB for transactional ACID workloads.", "retrieving-developer-knowledge"),
            ("Search available Google Cloud platform skills in the catalog to discover guidance for hybrid networking.", "finding-google-skills"),
            ("Decompile an ARM64 Mach-O executable to inspect function assembly instructions with REA.", "reverse-engineer-anything"),
            ("Transform our repository source code into an interactive knowledge graph with clustered communities using Graphify.", "graphify"),
            ("Check our session token consumption history and prepare a concise continuation handoff summary with ContextGuard.", "contextguard"),
            ("Orchestrate an intelligent workflow utilizing the Antigravity Python SDK for autonomous multi-agent systems.", "google-antigravity-sdk"),
            ("Build a scheduled background cron automation in Antigravity to compile daily metrics.", "automation"),
            ("Draft a GSD roadmap phase specification with verification criteria.", "gsd-plan-phase")
        ]
        for q, expected_skill in cases:
            res = self.router.route(q)
            self.assertEqual(res["decision"], "ROUTE", f"Expected ROUTE for query: '{q}', got {res}")
            self.assertIn(expected_skill, res["top8"], f"Expected '{expected_skill}' in top8 for query: '{q}', got {res['top8']}")

    def test_required_multi_skill_routing(self):
        """Verify multi-skill queries return all required skills in top 8."""
        multi_cases = [
            ("Audit web modal accessibility for keyboard navigation while checking modern CSS popover API alignment.", ["a11y-debugging", "modern-web-guidance"]),
            ("Examine network waterfall timelines and accelerate hero LCP image assets using Chrome DevTools instrumentation.", ["chrome-devtools", "debug-optimize-lcp"]),
            ("Trace browser session cookies, diagnose missing HttpOnly attributes, and inspect request redirect headers via DevTools MCP.", ["chrome-devtools", "cookie-debugging"]),
            ("Set up GCP service account authentication using ADC and execute gcloud CLI commands to inspect deployed resources.", ["gcloud", "google-cloud-recipe-auth"]),
            ("Draft a GSD roadmap phase specification, establish validation criteria, and execute wave-based task groups.", ["gsd-execute-phase", "gsd-plan-phase"]),
            ("Perform an audit of frontend UI components verifying WCAG contrast compliance, LCP element load times, and CSS View Transitions.", ["a11y-debugging", "debug-optimize-lcp", "modern-web-guidance"])
        ]
        for q, req_skills in multi_cases:
            res = self.router.route(q)
            self.assertEqual(res["decision"], "ROUTE", f"Expected ROUTE for multi-skill query: '{q}', got {res}")
            for s in req_skills:
                self.assertIn(s, res["top8"], f"Expected '{s}' in top8 for multi-skill query: '{q}', got {res['top8']}")

    def test_cross_provider_migration_routing(self):
        """Verify cloud migration queries mentioning external clouds route to GCP skills."""
        cross_cases = [
            ("Our organization intends to migrate static bucket assets from AWS S3 over to GCP Cloud Storage; how do we initialize our account?", ["google-cloud-recipe-onboarding"]),
            ("We currently host a PostgreSQL instance on Amazon RDS and wish to migrate it into Cloud SQL via gcloud command scripts.", ["gcloud", "google-cloud-recipe-onboarding"]),
            ("Explain architectural trade-offs between GCP Spanner and Amazon DynamoDB regarding multi-region ACID consistency.", ["retrieving-developer-knowledge"])
        ]
        for q, req_skills in cross_cases:
            res = self.router.route(q)
            self.assertEqual(res["decision"], "ROUTE", f"Expected ROUTE for cross-provider query: '{q}', got {res}")
            for s in req_skills:
                self.assertIn(s, res["top8"], f"Expected '{s}' in top8 for cross-provider query: '{q}', got {res['top8']}")

if __name__ == "__main__":
    unittest.main()
