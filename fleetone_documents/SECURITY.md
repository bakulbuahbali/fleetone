# FleetOne Documents Security

FleetOne Documents uses ACLs, record rules, and backend method authorization. A hidden button never constitutes authorization.

## Roles

- **Document User** — create/edit ordinary document metadata and add document-version evidence in allowed companies; no delete.
- **Document Officer** — inherits Document User and controls lifecycle, compliance refresh, expiry-review activities, and version-control operations.
- **Document Auditor** — read-only evidence access in allowed companies.
- **Document Manager** — Officer + Auditor + FleetOne Manager; controls reference masters, reassignment, retention exceptions, and guarded physical deletion.

There is no broad `base.group_user` CRUD grant.

## Company isolation

Global company rules restrict `fleetone.document`, `fleetone.document.line`, `fleetone.document.type`, `fleetone.document.tag`, and Driver compatibility registers to `company_ids`.

## Confidentiality

Ordinary Document Users may read unrestricted/internal documents plus restricted/confidential documents assigned to themselves. Officer/Manager/Auditor rules broaden visibility only inside the global allowed-company boundary.

Open/download methods independently call ORM access checking and enforce the company confidential-download policy. This prevents a visible or guessed object method from bypassing record rules.

## Lifecycle

Direct changes to `fleetone.document.state` **and archive/restore `active` transitions** are rejected unless they originate from the module's private in-process lifecycle token. Public workflow actions separately require Document Officer authorization. On non-draft records, confidentiality changes and latest-version selection are also Officer-controlled so UI hiding cannot be used as the security boundary.

Non-draft target reassignment requires Document Manager. The reassign wizard captures a mandatory reason and posts the change into chatter.

## Deletion and retention

Document User/Officer/Auditor do not receive document unlink ACLs. Manager deletion is allowed only when:
1. the document is Archived or Cancelled;
2. the company explicitly allows physical deletion; and
3. any configured retention period has elapsed.

Version-line deletion is Manager-only. Active/system reference masters also retain their source-level protection.

## Compatibility registers

`fleetone.driver.document.type` and `fleetone.driver.document` are read-only compatibility SQL views over canonical FleetOne Documents data. Their create/write/unlink methods fail closed.

