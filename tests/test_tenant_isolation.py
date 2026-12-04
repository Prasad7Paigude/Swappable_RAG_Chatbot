"""Tests for backend.services.tenant using no cloud calls.

Covers backend-facing tenant resolution: known IDs map to collections,
unknown/invalid IDs raise UnknownBusinessError, and the mapping reuses
the ingestion registry as the single source of truth.
"""

from __future__ import annotations

import unittest

from ingestion.config import BUSINESS_COLLECTIONS
from backend.services.tenant import (
    BUSINESS_COLLECTIONS as TENANT_BUSINESS_COLLECTIONS,
)
from backend.services.tenant import (
    UnknownBusinessError,
    resolve_business_collection,
)


class TestResolveKnownBusiness(unittest.TestCase):
    def test_home_services_maps_to_home_services_collection(self):
        self.assertEqual(
            resolve_business_collection("home-services"), "home_services"
        )

    def test_explicit_mapping_argument_is_honored(self):
        self.assertEqual(
            resolve_business_collection("biz-a", {"biz-a": "collection-a"}),
            "collection-a",
        )


class TestResolveUnknownBusiness(unittest.TestCase):
    def test_unknown_string_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection("unknown-biz")

    def test_unregistered_preset_ids_raise(self):
        for bid in ["restaurant", "cake_shop", "boutique_hotel"]:
            with self.assertRaises(UnknownBusinessError):
                resolve_business_collection(bid)

    def test_collection_name_as_business_id_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection("home_services")

    def test_business_id_is_exposed_on_exception(self):
        with self.assertRaises(UnknownBusinessError) as ctx:
            resolve_business_collection("nope")
        self.assertEqual(ctx.exception.business_id, "nope")


class TestResolveInvalidInput(unittest.TestCase):
    def test_none_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection(None)  # type: ignore[arg-type]

    def test_integer_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection(123)  # type: ignore[arg-type]

    def test_list_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection(["home-services"])  # type: ignore[arg-type]

    def test_bool_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection(True)  # type: ignore[arg-type]

    def test_empty_string_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection("")

    def test_whitespace_only_string_raises(self):
        with self.assertRaises(UnknownBusinessError):
            resolve_business_collection("   \n\t ")


class TestMappingIdentity(unittest.TestCase):
    def test_tenant_reuses_ingestion_registry(self):
        self.assertIs(TENANT_BUSINESS_COLLECTIONS, BUSINESS_COLLECTIONS)


if __name__ == "__main__":
    unittest.main()
