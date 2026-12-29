import unittest
from pathlib import Path

import xmlschema
import yaml

from generate_schemas import element_schema, generate_schemas


class NativeSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = xmlschema.XMLSchema("schema.xsd")

    def component(self, name):
        return element_schema(self.schema.elements[name], self.schema)

    def test_nested_choice_in_sequence(self):
        competitor = self.component("Competitor")
        self.assertEqual(competitor["required"], ["CompetitorId"])
        for name in ("Person", "PersonId", "Organisation", "OrganisationId",
                     "Discipline", "DisciplineId"):
            self.assertEqual(competitor["properties"][name],
                             {"$ref": f"#/components/schemas/{name}"})

    def test_top_level_choice_does_not_require_both_alternatives(self):
        parent = self.component("ParentOrganisation")
        self.assertEqual(set(parent["properties"]), {"OrganisationId", "Organisation"})
        self.assertNotIn("required", parent)

    def test_repeating_choice_has_unwrapped_arrays(self):
        result = self.component("ClassResult")
        for name in ("PersonResult", "TeamResult"):
            self.assertEqual(result["properties"][name], {
                "type": "array",
                "items": {"$ref": f"#/components/schemas/{name}"},
                "xml": {"name": name, "wrapped": False},
            })
        self.assertEqual(result["properties"]["EventClassId"],
                         {"$ref": "#/components/schemas/EventClassId"})
        self.assertNotIn("required", result)

    def test_required_repeating_children_have_min_items(self):
        person_name = self.component("PersonName")
        self.assertEqual(person_name["properties"]["Given"]["minItems"], 1)
        self.assertIn("Given", person_name["required"])

    def test_sequence_inside_choice(self):
        entry = self.component("Entry")
        self.assertEqual(entry["required"], ["EntryDate"])
        self.assertEqual(entry["properties"]["TeamName"],
                         {"$ref": "#/components/schemas/TeamName"})
        self.assertEqual(entry["properties"]["EventRaceId"]["type"], "array")

    def test_optional_repeating_sequence(self):
        contact = self.component("ContactData")
        self.assertNotIn("required", contact)
        for name in ("Address", "Tele"):
            self.assertEqual(contact["properties"][name]["type"], "array")

    def test_local_person_is_not_a_reference_to_the_global_person(self):
        groups = self.component("OrganisationMembershipList")["properties"]
        group = groups["OrganisationMemberships"]["items"]["properties"]
        member = group["Membership"]["items"]["properties"]
        person = member["Person"]["properties"]
        self.assertEqual(person["Id"]["type"], "integer")
        self.assertEqual(person["BirthDate"]["format"], "date-time")

    def test_simple_content_keeps_its_value_and_attributes(self):
        position = self.component("TeamMemberResult")["properties"]["Position"]["items"]
        self.assertEqual(position["properties"]["_text"]["type"], "integer")
        self.assertTrue(position["properties"]["type"]["xml"]["attribute"])

    def test_all_native_children_are_documented(self):
        for name, element in self.schema.elements.items():
            if element.type.is_simple():
                continue
            group = element.type.model_group
            if group is None:
                continue
            with self.subTest(name=name):
                children = {child.local_name for child in group.iter_elements()}
                properties = self.component(name).get("properties", {})
                self.assertEqual(children.difference(properties), set())


class OpenApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = yaml.safe_load(Path("openapi.yml").read_text(encoding="utf-8"))
        cls.paths = spec["paths"]
        cls.schemas = spec["components"]["schemas"]

    def test_checked_in_schemas_are_current(self):
        self.assertEqual(self.schemas, yaml.safe_load(generate_schemas())["schemas"],
                         "Run python3 generate_schemas.py --update")

    def test_native_competitor_examples(self):
        schema = xmlschema.XMLSchema("schema.xsd")
        operation = self.paths["/competitor"]["put"]
        for body in (operation["requestBody"], operation["responses"]["200"]):
            content = body["content"]["application/xml"]
            self.assertEqual(content["schema"]["$ref"], "#/components/schemas/Competitor")
            schema.validate(content["example"])

    def test_iof_messages(self):
        for path, root in (
            ("/events/iofxml", "EventList"),
            ("/event/iofxml/{eventId}", "EventList"),
            ("/organisations/iofxml", "OrganisationList"),
            ("/starts/event/iofxml", "StartList"),
            ("/results/event/iofxml", "ResultList"),
            ("/import/resultlist", "ResultList"),
        ):
            with self.subTest(path=path):
                operation = self.paths[path]
                if "get" in operation:
                    body = operation["get"]["responses"]["200"]
                else:
                    body = operation["post"]["requestBody"]
                ref = body["content"]["application/xml"]["schema"]["$ref"]
                self.assertEqual(ref, f"#/components/schemas/IOF{root}")
                message = self.schemas[f"IOF{root}"]
                self.assertEqual(message["xml"]["name"], root)
                self.assertEqual(message["xml"]["namespace"],
                                 "http://www.orienteering.org/datastandard/3.0")
                version = message["properties"]["iofVersion"]
                self.assertEqual(version["enum"], ["3.0"])
                self.assertTrue(version["xml"]["attribute"])

    def test_iof_result_and_extensions_use_their_own_types(self):
        result = self.schemas["IOFPersonResult"]["properties"]["Result"]
        self.assertFalse(result["xml"]["wrapped"])
        self.assertEqual(result["items"]["$ref"], "#/components/schemas/IOFResult")
        relay = self.schemas["IOFTeamMemberRaceResult"]["properties"]
        self.assertEqual(relay["Position"]["type"], "array")
        self.assertEqual(self.schemas["IOFResult"]["properties"]["Position"]["type"],
                         "integer")
        for name in ("IOFEvent", "IOFRace"):
            properties = self.schemas[name]["properties"]
            self.assertEqual(properties["Extensions"]["$ref"],
                             "#/components/schemas/EventorExtensions")


if __name__ == "__main__":
    unittest.main()
