"""techdoc quality guide: what each quality check measures and how to meet it.

One entry per check id. The Quality tab uses "what" as the tooltip of a passed item and
links every item to the guide page (quality-guide.html#<id>), which shows "how" and the
Markdown "example".
"""

DIMS = {
    'findable': ('Findable', 'Can a reader find the document and know what it is? Points for the frontmatter keys, known values and an opening paragraph.'),
    'structured': ('Structured', 'Is it organised like its kind? Points for sections, a first section that gives context, the shape of its type and the sections of its skeleton.'),
    'complete': ('Complete', 'Is there enough of it? Points for words, up to the target of its type.'),
    'connected': ('Connected', 'Is it part of the knowledge base? Points for links to and from other documents, sources, references and images.'),
    'current': ('Current', 'Can a reader trust it today? Points for a final status and a recent Date.'),
}

CHECKS = {
    'check-core-keys': {
        'title': 'Core keys',
        'dim': 'findable',
        'what': 'The frontmatter has the core keys: Author, Date, DocType, Category, WorkType, Status, Tag, Topic, Scope and Product.',
        'how': 'Add each missing key to the frontmatter, between the two `---` lines at the top of the file. One point per key. '
               'WorkType is `Knowledge` for a procedure, note, post or report, and Change, Incident, Task or Meeting for a record.',
        'example': '---\nAuthor: Ana Pérez\nCategory: Procedure\nDate: 2026-10-24\nDocType: How-to guide\nProduct: ADS\n'
                   'Scope: SAP Administration\nStatus: Released\nTag: certificate, renewal\nTopic: Security\nWorkType: Knowledge\n---',
    },
    'check-known-values': {
        'title': 'Known values',
        'dim': 'findable',
        'what': 'Status, Priority, DocType, Category and WorkType use values the theme knows, so lists, colours and filters work.',
        'how': 'Use one of these values. Status: New, Open, Draft, Planned, Completed, Released, Finished, Successful, Degraded, '
               'Deprecated, Obsolete, Withdrawn, Rejected. Priority: Critical, Very high, High, Medium, Normal, Low. '
               'DocType: Tutorial, How-to guide, Reference, Explanation. Category: Procedure, Note, Post, Report, Template, '
               'Record, Minutes. WorkType: Knowledge, Change, Incident, Task, Meeting. An older `Category: Change` '
               '(or Incident, Task, Meeting) is not a known Category: move the type of work to WorkType. '
               'The list is in the `quality` block of `theme.json`.',
        'example': 'Category: Procedure\nDocType: How-to guide\nPriority: Normal\nStatus: Released\nWorkType: Knowledge',
    },
    'check-work-category': {
        'title': 'Category goes with WorkType',
        'dim': 'findable',
        'what': 'Category (the form of the document) goes with WorkType (the type of work). A wrong pair costs 3 points.',
        'how': 'WorkType: Knowledge goes with Category: Procedure, Note, Post, Report or Template. Change, Incident and Task '
               'go with Category: Record. Meeting goes with Category: Minutes. The pairs are in `work_categories`, in the '
               '`quality` block of `theme.json`.',
        'example': 'Category: Record\nWorkType: Incident',
    },
    'check-opening': {
        'title': 'Opens with a paragraph',
        'dim': 'findable',
        'what': 'The document starts with a paragraph that says what it is for. Link previews, the feed and the search use it.',
        'how': 'Write it before or right after the first `##` heading, ahead of any second section. Say what the document is for in '
               'the first sentence: descriptions keep about 160 characters. Lists, tables, notes, quotes, code and skeleton text do not count.',
        'example': '## Introduction\n\nRenew the Adobe ReaderRights credential before it expires and register it in ADS.',
    },
    'check-sections': {
        'title': 'Two or more sections',
        'dim': 'structured',
        'what': 'The body is split into `##` sections, so readers can skim it and the table of contents works.',
        'how': 'Start each part with a level-2 heading. One section gives 3 of the 5 points.',
        'example': '## Description\n\nWhat this is about.\n\n## Steps\n\n1. First step.',
    },
    'check-context': {
        'title': 'Opens with context',
        'dim': 'structured',
        'what': 'The first section gives context: Description, Introduction, Overview, Summary, Objective, Context or Problem.',
        'how': 'Make the first `##` section one of those names, and say in a few lines what the document is for and when to use it.',
        'example': '## Introduction\n\nThe ReaderRights credential expires every year. This guide renews it.',
    },
    'check-doctype-fit': {
        'title': 'Fits its DocType',
        'dim': 'structured',
        'what': 'The body has the shape of its DocType.',
        'how': 'How-to guide: three or more numbered steps, or a command in a code block. Tutorial: both. '
               'Reference: a table, or a list of five or more items. Explanation: three or more sections. '
               'Without a DocType, set one first.',
        'example': '1. Open transaction SU01.\n2. Enter the user name.\n3. Click Change.\n\n```bash\nsapcontrol -nr 00 -function GetProcessList\n```\n\n'
                   '| Parameter | Value |\n|---|---|\n| login/min_password_lng | 8 |',
    },
    'check-skeleton-section': {
        'title': 'Skeleton sections',
        'dim': 'structured',
        'what': 'The document has the sections of its skeleton, the template for its Category or WorkType.',
        'how': 'Add each missing section as a `##` heading, with its content. Similar names count: Overview also matches '
               'Description, Introduction or Information; Impact matches Scope, Risk or Justification; Rollback matches '
               'Fallback or Backout; Verification matches Validation or Check; Resolution matches Solution or Fix; '
               'Implementation Plan matches Plan, Steps or Procedure; Result matches Outcome, Review or Closure; '
               'Investigation matches Analysis, Diagnosis or Symptoms; Follow-up Actions matches Actions, Prevention or '
               'Lessons learned; Subtasks matches Steps, Checklist or Plan; Decisions matches Conclusions or Agreed. '
               'A References section in a skeleton is scored once, under Connected. '
               'The skeletons are listed at the end of this page.',
        'example': '## Timeline\n\n- 09:10 Alert received.\n- 09:25 Service restarted.',
    },
    'check-third-section': {
        'title': 'Three or more sections',
        'dim': 'structured',
        'what': 'Documents without a skeleton for their Category get full points with three or more sections.',
        'how': 'Split the content into at least three `##` sections, or set a Category that has a skeleton.',
        'example': '## Description\n\n## Steps\n\n## References',
    },
    'check-empty-section': {
        'title': 'No empty sections',
        'dim': 'structured',
        'what': 'Every heading has content under it.',
        'how': 'Write something under the empty heading, or remove the heading. Each empty section costs 3 points, at most 6.',
        'example': '## Rollback\n\nRestore the previous kernel from /usr/sap/SID/SYS/exe/old.',
    },
    'check-skeleton-text': {
        'title': 'No skeleton text left',
        'dim': 'structured',
        'what': 'The example text of the skeleton, such as "Step one" or "List prerequisites here.", has been replaced.',
        'how': 'Replace every line of example text from the skeleton with your own content.',
        'example': '',
    },
    'check-words': {
        'title': 'Long enough for its type',
        'dim': 'complete',
        'what': 'The body reaches the word target of its type: how-to guide 150, reference 200, explanation 500, '
                'tutorial 800, records 60. Code blocks do not count.',
        'how': 'Explain the why, the prerequisites and the result, not only the commands. A document under 50 words '
               '(records: 20) gets at most 3 points. Words beyond the target add nothing.',
        'example': '',
    },
    'check-backlinks': {
        'title': 'Other documents link to it',
        'dim': 'connected',
        'what': 'At least one other document links to this one, so readers can reach it by following links.',
        'how': 'In a related document, add a link to this file. The page then lists it under "Linked from".',
        'example': 'See also [Renew the ReaderRights credential](SAP-BC-ADS-READERRIGHTS.md).',
    },
    'check-internal-link': {
        'title': 'Links to a related document',
        'dim': 'connected',
        'what': 'The document links to another document of the knowledge base.',
        'how': 'Link to the file name with the `.md` extension. KB4IT turns it into a link to the page. '
               'A link to a section adds `#` and the section id.',
        'example': 'Before you start, [stop the batch jobs](SAP-BC-TSK-SUSPEND-JOBS.md#steps).',
    },
    'check-source': {
        'title': 'Cites a source',
        'dim': 'connected',
        'what': 'The document cites an external source: an SAP note, vendor documentation, a ticket.',
        'how': 'Add a web link. SAP notes named in the text ("note 736902") are also shown in the Details tab.',
        'example': 'See [SAP Note 736902](https://me.sap.com/notes/736902) and the '
                   '[ADS documentation](https://help.sap.com/docs/).',
    },
    'check-references': {
        'title': 'References section',
        'dim': 'connected',
        'what': 'A section named References, Documentation or Related collects the links.',
        'how': 'Add a `## References` section at the end, with one link per line.',
        'example': '## References\n\n- [SAP Note 736902](https://me.sap.com/notes/736902)\n- [Restore the database](RESTORE-DB.md)',
    },
    'check-image': {
        'title': 'Image or diagram',
        'dim': 'connected',
        'what': 'The document has an image or a diagram.',
        'how': 'Copy the image to `source/resources/images/` and link it with a descriptive alt text, which becomes '
               'the caption. A Mermaid code block also counts.',
        'example': '![User list in transaction SU01](resources/images/su01-users.png)\n\n```mermaid\nflowchart LR\n  A[Alert] --> B[Restart]\n```',
    },
    'check-broken-link': {
        'title': 'Working links',
        'dim': 'connected',
        'what': 'Every link to another document points to a document that exists.',
        'how': 'Check the file name and its `.md` extension, or create the missing document. Each broken link costs 3 '
               'points. `kb4it verify` lists them all.',
        'example': '[Restore the database](RESTORE-DB.md)',
    },
    'check-missing-image': {
        'title': 'Images present',
        'dim': 'connected',
        'what': 'Every image the document shows exists in the source folder.',
        'how': 'Copy the file to the path in the link, under `source/`, or correct the path. Each missing image costs '
               '3 points; the page shows a grey box instead.',
        'example': '![Transport log](resources/images/stms-log.png)',
    },
    'check-author-profile': {
        'title': 'Profiles for the people it names',
        'dim': 'connected',
        'what': 'A document names a person readers can look up: role, team, how to reach them.',
        'how': 'Add a file whose name starts with `PROFILE-`, such as `PROFILE-JANE-DOE.md`, with the title `# Jane Doe`, '
               '`ProfileOf: Author` and at least one contact key. The '
               "person's page then shows the profile. Each person without a profile costs 2 points, and the profile "
               'checks cost at most 4 points per document. They apply once the knowledge base has a profile '
               '(`author_profiles` in the `quality` block of `theme.json`: `auto`, `true` or `false`). While the '
               'editor is on, the Quality tab links to the Add page with the Person profile skeleton.',
        'example': '---\nEmail: jane.doe@example.org\nRole: Basis administrator\nTeam: SAP Basis\n---\n\n'
                   '# Jane Doe\n\nRuns the SAP Basis on-call rota.',
    },
    'check-author-contact': {
        'title': 'Contact details in profiles',
        'dim': 'connected',
        'what': 'The profile tells readers how to reach the person.',
        'how': 'Add one of the contact keys to the profile: Email, Phone, Chat or Url (`people.contact_keys` in '
               '`repo.json` may list others). A private key (`people.private`) does not count, because readers cannot '
               'see it. Each person without contact details costs 1 point.',
        'example': 'Email: jane.doe@example.org',
    },
    'check-final-status': {
        'title': 'Final status',
        'dim': 'current',
        'what': 'The Status is final: Released, Completed, Finished, Successful or Degraded.',
        'how': 'When the document is ready, set a final status. A draft or an open item gets fewer points '
               '(records: 10 of 20).',
        'example': 'Status: Released',
    },
    'check-freshness': {
        'title': 'Recently reviewed',
        'dim': 'current',
        'what': 'The Date is recent. The points halve every 3 years for how-to guides and tutorials, 4 for references '
                'and 8 for explanations. Records do not lose points with age.',
        'how': 'Review the content: check commands, versions and screenshots. Then set the Date to the day of the review.',
        'example': 'Date: 2026-10-24',
    },
    'check-dated': {
        'title': 'Dated',
        'dim': 'current',
        'what': 'The document has a Date in a format KB4IT reads.',
        'how': 'Add a `Date` key as `YYYY-MM-DD`, `YYYY-MM-DD HH:MM` or `YYYY-MM-DD HH:MM:SS`.',
        'example': 'Date: 2026-10-24',
    },
}
