# eventor-api-openapi-spec

[![Validate OpenAPI spec](https://github.com/orienteering-oss/eventor-api-openapi-spec/actions/workflows/validate.yml/badge.svg)](https://github.com/orienteering-oss/eventor-api-openapi-spec/actions/workflows/validate.yml)

OpenAPI spec / Swagger for the Eventor API: [openapi.yml](./openapi.yml).

You can browse the [Swagger UI](https://orienteering-oss.github.io/eventor-api-openapi-spec) for this spec, but it will not work because of CORS. You can use it to browse and create cURL commands that you can execute in your own terminal. Or you could import the OpenAPI spec into Postman and make your calls from there.

**What is Eventor?** Eventor is the event system for [orienteering](https://en.wikipedia.org/wiki/Orienteering) races in different countries, so if you want to arrange an orienteering event, you will probably register it in your local Eventor system to make other people see it and for them to register to your event (and where you can upload results after the event is done).

## Usage of the Eventor API

To use the Eventor API, you need an API key.

The different Eventor websites are:

- [Norwegian Eventor](https://eventor.orientering.no/)
- [Swedish Eventor](https://eventor.orientering.se/)
- [Australian Eventor](https://eventor.orienteering.asn.au/)
- [International Eventor](https://eventor.orienteering.sport/) (previously `eventor.orienteering.org`, which still redirects)

Add `/api/documentation` to either of the URLs to get the documentation for that particular Eventor website (the documentation is also included in the OpenAPI specification).

### Differences between Eventor instances

The Eventor instances expose nearly the same API.
This OpenAPI spec is a superset that documents every endpoint across all four instances.
The endpoints that are not available on every instance are:

| Endpoint                    | NO  | SE  | AU  | Intl |
| --------------------------- | :-: | :-: | :-: | :-:  |
| `GET /memberships`          |  –  |  –  |  ✓  |  –   |
| `GET /wrsevents`            |  –  |  –  |  –  |  ✓   |
| `GET /wrsresults/event`     |  –  |  –  |  –  |  ✓   |

All other endpoints are common to all four instances, including the IOF XML 3.0 variants (`/events/iofxml`, `/event/iofxml/{eventId}`, `/organisations/iofxml`, `/starts/event/iofxml`, `/results/event/iofxml`).
Note that some of the IOF XML endpoints are not listed on every instance's `/api/documentation` page even though they work — the OpenAPI spec is the more complete reference.

## XML schemas

Eventor's native XML and IOF XML 3.0 use some of the same element names with different structures. For example, `GET /results/event` uses `ResultList`, while `GET /results/event/iofxml` and `POST /import/resultlist` use `IOFResultList`.

The native schemas come from [Eventor's published XSD](https://eventor.orientering.se/api/schema), checked in as [schema.xsd](./schema.xsd). Alternatives in a choice appear as individually optional properties. For example, a `Competitor` can contain either `PersonId` or `Person`. Repeated children appear as unwrapped arrays. Use the XSD for ordering and choice constraints. Individual Eventor instances can differ from the published schema.

The `IOF` components describe the message roots and common fields in events, organisations, start lists and results. The [IOF datastandard-v3 XSD](https://github.com/international-orienteering-federation/datastandard-v3) defines the full format. The `EventorExtensions` schema documents Eventor-specific children of `<Extensions>` on events and races.

To regenerate the schemas and run the tests from the repository root, install `xmlschema` and `PyYAML` in your Python environment, then run

```sh
python3 generate_schemas.py --update
python3 -m unittest discover -s test
sh test/api-spec_validation_test.sh
```

## See also

- IOF XML 3.0 and its JSON Schema equivalent: [orienteering-oss/iof-orienteering-data-schemas](https://github.com/orienteering-oss/iof-orienteering-data-schemas)
- Java helper library for converting XML from Eventor to JSON objects (and back): [orienteering-oss/iof-xml](https://github.com/orienteering-oss/iof-xml)
- Typed ReScript, JavaScript, and TypeScript client for the native Eventor and IOF XML endpoints: [mikaello/rescript-eventor](https://github.com/mikaello/rescript-eventor)
- ReScript and TypeScript parser for IOF XML 3.0: [mikaello/rescript-iof-xml](https://github.com/mikaello/rescript-iof-xml)
- GraphQL facade for the Eventor API: [mikaello/eventor-graphql-api](https://github.com/mikaello/eventor-graphql-api)
