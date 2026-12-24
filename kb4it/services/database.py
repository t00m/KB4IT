#!/usr/bin/env python
"""
# Author: Tomás Vírseda <tomasvirseda@gmail.com>
# License: GPLv3
# Description: In-memory database for KB4IT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kb4it.core.types import DBRecord

from kb4it.core.dateclass import date_key_names
from kb4it.core.documents import TEXT_KEYS
from kb4it.core.exceptions import ConfigError
from kb4it.core.people import People
from kb4it.core.service import Service
from kb4it.core.util import (get_hash_from_list, guess_datetime, html_id_for,
                             sort_dictionary, valid_filename)
from kb4it.core.log import q


def hidden_properties(repo: dict) -> list[str]:
    """Return repo.json 'hidden_properties': properties left out of the properties page only."""
    value = repo.get("hidden_properties") or []
    if not isinstance(value, list) or not all(isinstance(key, str) for key in value):
        raise ConfigError("repo.json 'hidden_properties' must be a list of property names")
    return list(value)


class Database(Service):
    """KB4IT database class."""

    db = {}
    keys = {}
    keys_doc = {}
    sorted_docs = []
    cache_props = {}
    cache_docs_by_kvpath = {}
    cache_keys_by_doc = {}
    cache_docs_sorted_by_date = {}
    cache_all_values_for_key = {}

    def _initialize(self):
        """Initialize database module."""
        self.srvbes = self.get_service("Backend")
        repo = self.srvbes.get_dict("repo")
        self.db: dict[str, DBRecord] = {}
        self.keys = {
            "all": [],
            "blocked": ["Title", "SystemPage", *TEXT_KEYS, *sorted(date_key_names(repo))],
            "custom": [],
            "theme": [],
            "ignored": repo.get("ignored_keys") or [],
            "hidden": hidden_properties(repo),
        }
        self.keys_doc = {}
        self.sorted_docs = []
        self.cache_props = {}
        self.cache_docs_by_kvpath = {}
        self.cache_keys_by_doc = {}
        self.cache_docs_sorted_by_date = {}
        self.cache_all_values_for_key = {}
        # Author profiles: kept apart from the documents (see core/people.py).
        self.people = People()
        self.ignore_key("Title")

    def del_document(self, docId):
        """Delete a document node from database."""
        key = f"{docId}.md"
        try:
            del self.db[key]
            self.sorted_docs = []
            self.cache_docs_sorted_by_date = {}
            self.log.debug("[DATABASE] DOC_DELETE doc=%s", q(docId))
            self.sort_database()
        except KeyError:
            self.log.debug("[DATABASE] DOC_NOT_FOUND doc=%s", q(docId))

    def add_document(self, docId: str):
        """Add a new document node to the database ('name.md')."""
        self.db[docId] = {}
        self.log.debug("[DATABASE] DOC_ADD doc=%s", q(docId))

    def add_document_key(self, docId, key, value):
        """Add a new key/value node for a given document."""
        try:
            alist = self.db[docId][key]
            alist.append(value)
            self.db[docId][key] = alist
        except KeyError:
            self.db[docId][key] = [value]

    def get_blocked_keys(self):
        """Return blocked keys."""
        return self.keys["blocked"]

    def get_ignored_keys(self):
        """Return ignored keys."""
        return self.keys["ignored"]

    def get_hidden_keys(self):
        """Return the properties left out of the properties page (repo.json hidden_properties)."""
        return self.keys["hidden"]

    def ignore_key(self, key):
        """Add given key to ignored keys list."""
        self.keys["ignored"].append(key)

    def sort_database(self):
        """
        Build a list of documents.
        Documents sorted by the given date attribute in descending order.
        """
        if len(self.sorted_docs) == 0:
            self.sorted_docs = self.sort_by_date(list(self.db.keys()))

    def sort_by_date(self, doclist=None):
        """Build a list of documents sorted by timestamp desc."""
        if doclist is None or len(doclist) == 0:
            doclist = list(self.db.keys())
        list_hash = get_hash_from_list(sorted(doclist))
        if list_hash not in self.cache_docs_sorted_by_date:
            adict = {}
            undated = []
            for docId in doclist:
                if self.is_system(docId):
                    continue
                sdate = self.get_doc_timestamp(docId)
                dt = guess_datetime(sdate) if sdate else None
                if dt is None:
                    if sdate:
                        self.log.warning(f"[DATABASE] DATE_INVALID doc={q(docId)} value={q(sdate)}")
                    undated.append(docId)
                    continue
                adict[docId] = dt
            sorted_docs = [docId for docId, _ in sort_dictionary(adict)] + sorted(undated)
            self.cache_docs_sorted_by_date[list_hash] = sorted_docs
        return self.cache_docs_sorted_by_date[list_hash]

    def get_documents(self):
        """Return the list of sorted docs."""
        self.sort_database()
        return self.sorted_docs

    def get_documents_count(self):
        """Return total number of non-system documents."""
        return len(self.get_documents())

    def get_doc_timestamp(self, docId) -> str:
        """Get timestamp for a given document."""
        try:
            return self.db[docId]["Date"][0]
        except KeyError:
            self.log.debug(f"[DATABASE] DATE_MISSING doc={q(docId)}")
            return None

    def is_system(self, docId):
        """Return True if the document is a system-generated page."""
        return "SystemPage" in self.db.get(docId, {})

    def get_doc_properties(self, docId):
        """Return a dictionary with the properties of a given docId.
        Additionally, the dictionary will contain an extra entry foreach
        property with its Url:
        """
        try:
            return self.cache_props[docId]
        except KeyError:
            props = {}
            try:
                for key in self.db[docId]:
                    if key == "Title":
                        props[key] = self.db[docId][key][0]
                        key_url = "%s_Url" % key
                        props[key_url] = html_id_for(docId)
                    else:
                        props[key] = self.db[docId][key]
                        n = 0
                        for value in self.db[docId][key]:
                            key_value_url = "{}_{}_Url".format(key, value)
                            props[key_value_url] = "{}_{}.html".format(
                                valid_filename(key), valid_filename(value)
                            )

                            key_value_url = "%s_%d_Url" % (key, n)
                            props[key_value_url] = "{}_{}.html".format(
                                valid_filename(key), valid_filename(value)
                            )
                            n += 1
            except KeyError:
                # docId not in self.db,  return empty props rather than raising
                pass
            self.cache_props[docId] = props
            return self.cache_props[docId]

    def get_values(self, docId, key):
        """Return a list of values given a document and a key."""
        try:
            return self.db[docId][key]
        except KeyError:
            return [""]

    def get_all_values_for_key(self, key):
        """Return a list of all values for a given key sorted alphabetically."""
        try:
            return self.cache_all_values_for_key[key]
        except KeyError:
            values = []
            for docId in self.db:
                try:
                    values.extend(self.db[docId][key])
                except KeyError:
                    pass
            values = list(set(values))
            values.sort(key=lambda y: y.lower())
            self.cache_all_values_for_key[key] = values
            return self.cache_all_values_for_key[key]

    def get_custom_keys(self, docId):
        """Return a list of custom keys sorted alphabetically."""
        try:
            return self.keys_doc[docId]
        except KeyError:
            custom_keys = []
            keys = self.get_doc_keys(docId)
            for key in keys:
                if key not in self.keys["ignored"]:
                    custom_keys.append(key)
            custom_keys.sort(key=lambda y: y.lower())
            self.keys_doc[docId] = custom_keys
            return self.keys_doc[docId]

    def get_keys(self):
        """Return dictionary of keys (ignored, theme, and all)"""
        self.get_all_keys()
        self.get_theme_keys()
        return self.keys

    def get_all_keys(self):
        """Return all keys in the database sorted alphabetically."""
        if len(self.keys["all"]) > 0:
            return self.keys["all"]

        keys = set()
        database = self.get_documents()
        for docId in database:
            for key in self.get_doc_keys(docId):
                if key not in self.keys["blocked"]:
                    keys.add(key)
        keys = list(keys)
        keys.sort(key=lambda y: y.lower())
        self.keys["all"] = keys
        return self.keys["all"]

    def get_theme_keys(self):
        """Return all keys in the database sorted alphabetically."""
        if len(self.keys["theme"]) > 0:
            return self.keys["theme"]

        keys = set(self.get_all_keys())
        for key in self.keys["ignored"]:
            try:
                keys.remove(key)
            except KeyError:
                pass
        for key in self.keys["blocked"]:
            try:
                keys.remove(key)
            except KeyError:
                pass
        keys = list(keys)
        keys.sort(key=lambda y: y.lower())
        self.keys["theme"] = keys
        return self.keys["theme"]

    def get_docs_by_key_value(self, key, value):
        """Return a list documents for a given key/value sorted by date."""
        kvpath = f"{key}-{value}"
        cached = kvpath in self.cache_docs_by_kvpath
        if not cached:
            docs = []
            for docId in self.db:
                if key in self.db[docId]:
                    if value in self.db[docId][key]:
                        docs.append(docId)
            self.cache_docs_by_kvpath[kvpath] = self.sort_by_date(docs) if docs else []
            self.log.debug(f"[DATABASE] KV_SEARCH key={q(key)} value={q(value)} count={len(self.cache_docs_by_kvpath[kvpath])}")
        return self.cache_docs_by_kvpath[kvpath]

    def get_docs_by_date_range(self, ds, de) -> list:
        """Return documents whose Date falls within [ds, de]."""
        doclist = []
        for docId in self.db:
            ts = self.get_doc_timestamp(docId)
            if ts is None:
                continue
            dt = guess_datetime(ts)
            if dt >= ds and dt <= de:
                doclist.append(docId)
        return doclist

    def get_doc_keys(self, docId):
        """Return a list of keys for a given docId sorted alphabetically."""
        try:
            return self.cache_keys_by_doc[docId]
        except KeyError:
            keys = []
            try:
                for key in self.db[docId]:
                    keys.append(key)
                keys.sort(key=lambda y: y.lower())
            except KeyError:
                self.log.warning("[DATABASE] DOC_NOT_IN_DB doc=%s", q(docId))
            self.cache_keys_by_doc[docId] = keys
            return self.cache_keys_by_doc[docId]

    def get_sort_attribute(self):
        """Return the document attribute used for chronological sorting."""
        return "Date"
