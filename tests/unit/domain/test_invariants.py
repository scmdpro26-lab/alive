"""
Unit tests validating Core Architectural Invariants for Gate A.
"""

import ast
import os
import unittest
from pathlib import Path

from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.actions.action_request import ActionRequest
from autolive.domain.actions.action_types import ActionDomain, AudioPriority
from autolive.domain.actions.action_decision import ActionDecision
from autolive.domain.contracts.traceable import TraceContext


class TestArchitecturalInvariants(unittest.TestCase):

    def test_invariant_pure_domain_no_external_vendor_imports(self):
        """
        Invariant Check: autolive/domain MUST NOT import 3rd party vendor libs.
        (e.g., obsws_python, TikTokLive, sounddevice, fastapi, redis, pydantic, etc.)
        Only Python standard library is allowed in domain.
        """
        domain_path = Path(__file__).parent.parent.parent.parent / "autolive" / "domain"
        forbidden_modules = {
            "obsws_python",
            "TikTokLive",
            "sounddevice",
            "pygame",
            "pydub",
            "fastapi",
            "uvicorn",
            "redis",
            "kafka",
            "openai",
            "requests",
            "aiohttp",
            "httpx",
            "langchain",
        }

        for root, _, files in os.walk(domain_path):
            for file in files:
                if file.endswith(".py"):
                    full_path = os.path.join(root, file)
                    with open(full_path, "r", encoding="utf-8") as f:
                        tree = ast.parse(f.read(), filename=file)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    pkg = alias.name.split(".")[0]
                                    self.assertNotIn(
                                        pkg,
                                        forbidden_modules,
                                        f"Forbidden import '{pkg}' found in domain file: {file}",
                                    )
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    pkg = node.module.split(".")[0]
                                    self.assertNotIn(
                                        pkg,
                                        forbidden_modules,
                                        f"Forbidden from-import '{pkg}' found in domain file: {file}",
                                    )

    def test_invariant_event_distinct_from_action(self):
        """
        Invariant 1: Event != Action.
        Events represent past immutable facts, Actions represent arbitrated execution requests.
        """
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"text": "Hello"},
        )
        action = ActionRequest.create(
            action_type="TTS_INTERACTIVE",
            domain=ActionDomain.AUDIO,
            priority=AudioPriority.TTS_INTERACTIVE,
            payload={"text": "Welcome to live!"},
            trace_context=event.trace_context,
        )

        self.assertNotEqual(type(event), type(action))
        self.assertEqual(event.trace_context.event_id, action.trace_context.event_id)
        self.assertEqual(event.trace_context.correlation_id, action.trace_context.correlation_id)
        self.assertIsNotNone(action.trace_context.action_id)

    def test_traceability_chain_propagation(self):
        """
        Invariant: correlation_id -> event_id -> action_id -> decision_id
        """
        trace = TraceContext()
        trace = trace.with_event("evt_001")
        trace = trace.with_intent("intent_query_price")
        trace = trace.with_action("act_tts_001")
        trace = trace.with_decision("dec_001")
        trace = trace.with_execution("exe_001")

        self.assertEqual(trace.event_id, "evt_001")
        self.assertEqual(trace.intent_id, "intent_query_price")
        self.assertEqual(trace.action_id, "act_tts_001")
        self.assertEqual(trace.decision_id, "dec_001")
        self.assertEqual(trace.execution_id, "exe_001")


if __name__ == "__main__":
    unittest.main()
