# Client quotes (testimonials)

`testimonials.json` feeds the quote block on the industry pages (`/industries/<slug>/`).
The block only appears when a page has at least one quote in its language, so an empty
list shows nothing. Add only real quotes that the client has approved for publication.

```json
[
  {
    "industries": ["banking"],
    "role": { "en": "Head of Core Banking", "de": "Leiter Kernbankensystem" },
    "org": { "en": "Private bank, Switzerland", "de": "Privatbank, Schweiz" },
    "text": { "en": "…", "de": "…" },
    "case": "private-bank-austria-transact-upgrade"
  }
]
```

- `industries`: slugs: banking, maritime, retail, pharma, oil-gas, utilities, transport, airlines
- `role` / `org`: no names needed; role and type of organisation are enough
- `case` (optional): links the quote to a case under `/track-record/<case>/`
- A language missing from `text` hides the quote on that language's page.
