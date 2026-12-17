# Final license and reuse check

Run this after the scientific and presentation checks, before the final handoff of a reader or seminar. Use the result in the [site footer and confirmation workflow](site-footer.md); that reference owns creator/model attribution and exact-wording approval. Recheck reuse before a later requested publication when the source, included assets, or intended distribution has changed. Collect notices during source reading; reuse verified evidence when it still covers the final package. This is practical, sourced reuse guidance, not a legal determination.

## Verify what the terms cover

- Check the supplied paper's notices, its official version-specific landing page, and relevant publisher or repository terms. Open the actual license or permission statement. Record the work, authors or credited rights holder, edition/version or commit, evidence URL or local notice location, exact license name/version, and check date. If the evidence conflicts or cannot be reached, report that instead of guessing.
- A repository's code license does not automatically cover its papers. Verify its stated scope and any file-level exceptions. Likewise, do not transfer a preprint's license to a publisher's edition. [arXiv's guidance](https://info.arxiv.org/help/license/index.html) explicitly allows different versions to have different licenses; its own non-exclusive distribution license is not a general reuse license for readers.
- Inspect the materials actually included: copied text/captions, original or modified figures, tables, attached PDFs, supplementary code or formal proofs, and bundled fonts/rendering libraries. Group items with the same evidence and terms, but identify exceptions individually. A paper's open license may exclude a third-party figure. Linking to a source and redistributing a local copy are different uses.
- Distinguish the newly written explanation and diagrams from reused material. Do not assign a new license to the whole output without authorization, or claim ownership of others' material. Preserve required notices for bundled software and assets; do not apply their software license to the scientific prose. Record known confidentiality or access restrictions separately from copyright terms.

## Interpret cautiously and concretely

A hierarchical explanation is not automatically a derivative work in the legal sense. In US copyright guidance, facts, ideas, and methods are distinguished from their protected expression. Apply that distinction to the actual prose and assets; do not promise that a particular detailed paraphrase or diagram is exempt. State the jurisdiction when relying on a legal exception. [US Copyright Office: what copyright protects](https://www.copyright.gov/help/faq/faq-protect.html).

Credit is required scholarly practice, but credit alone does not supply permission. Similarly, a freely accessible PDF, an internal audience, or research use does not by itself establish redistribution rights. Fair use/fair dealing can matter, but do not guarantee an exception or invent a safe word-count threshold. Seek a focused rights-holder or qualified legal clarification only when an unresolved issue is material to the intended distribution. [US Copyright Office: fair use](https://www.copyright.gov/fair-use/).

Use the following as orientation, then check the exact license text and intended use. These are not automatic verdicts on the entire HTML package:

| Verified terms | Practical implication to explain |
| --- | --- |
| [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Permits sharing and adaptation, including commercially, subject to credit, a license link, change notices, and the other terms. Preserve supplied notices and do not imply endorsement or add restrictions on the licensed material. |
| [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Adds ShareAlike for publicly shared adaptations, using the same or an officially compatible license. Distinguish an adaptation from a collection; do not automatically put unrelated site code or independent explanation under ShareAlike. |
| [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and NC combinations | The license grant is limited to noncommercial uses; apply any additional SA or ND terms too. Company-internal sharing and charging no fee do not establish that a use is noncommercial. |
| [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/legalcode.en) and ND combinations | Subject to other applicable terms, 4.0 permits producing adaptations but does not license providing them to the public (defined as “Share”). Check the actual audience and distribution; “internal” alone does not settle this definition. Determine which reused elements are adapted; do not infer that every new summary is forbidden. Mere format conversion is not itself an adaptation. Other versions and combinations need their own check. |
| [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) or verified public-domain status | Explain the absence of the applicable copyright restrictions for the covered material. Keep scholarly attribution and check third-party exceptions and other relevant rights. |
| Custom terms, all rights reserved, no notice, or unclear scope | Describe the verified grant, if any. Otherwise say that permission for the relevant copied material has not been established. This is not a finding that every independently written summary is prohibited. |

For adaptation/collection distinctions and the application of NC, consult the [Creative Commons FAQ](https://creativecommons.org/faq/). Interpret only conditions relevant to the actual deliverable. Keep the paper, reused assets, and independent contributions distinct rather than declaring the package simply “open” or “closed.”

## Give the user a useful final note

State the verified license and its evidence, the covered components, the material sharing conditions, and any unresolved exceptions. Tailor the note to a stated audience or use; if distribution is unspecified, state the conditions without promising clearance for every future use. Express a conclusion as permission under the identified license, not a universal legal guarantee.

Use third-person wording in the public notice and distinguish the roles. When no applicable license is established, remind the **creator of the summary** about their own distribution of the summary and included materials. Do not address that reminder to readers or imply that the creator is responsible for other people's onward distribution. When a license is verified, explain the conditions **readers who reuse the covered material** must follow, such as attribution, change notices, ShareAlike, or limits on commercial use and adaptation. Keep the statement scoped to the material actually covered by that license.

For example, only when supported by the evidence:

> The paper (version/date) is licensed under CC BY 4.0 [source]. Readers may share and adapt its covered material, including commercially, provided they retain the required credit and notices, link to the license, and identify changes. The included figures are covered by the same notice. This summary identifies its explanatory changes; it does not imply endorsement by the authors.

**When no license information is found, include this reminder in both the deliverable and final response:**

> No license information was found. The creator of this summary is responsible for ensuring that their distribution of the summary and its included materials complies with applicable copyright law.

Add what was checked, and identify any unresolved copied figures, passages, or attachments. If a notice exists but its scope or applicability cannot be verified, state that narrower uncertainty and include the same copyright-responsibility reminder. Do not label missing information “public domain,” “free to share with attribution,” or “cannot be shared.” Continue the authorized explanation work; an absent license alone is not a reason to withhold a useful draft. An actual restriction affecting a requested distribution must be reported, with the specific permission or change needed.

## Make the note travel with the artifact

Save a compact, editable `rights.html` beside the deliverable, or use an existing accessible credits page that contains the same information. Include the check date, source evidence and scope, component-specific conditions, required credits, and unresolved items. Keep the short user-facing conclusion prominent. Preserve any license/notice files required for included assets.

- **Reader:** use `site_footer.rights` for the concise public statement and `site_footer.rights_url` to link the local rights page, as defined in the [reader contract](reader-contract.md). Retain actual scientific citations and useful existing root `sources` links. Do not add licensing as a scientific tree node or change reviewed summary prose merely to append it.
- **Seminar:** place the same concise statement and link in the static deck-level footer, following the [deck contract](../subskills/scientific-work-slides/references/html-deck.md). Reuse a shared rights page when appropriate, but include any slide-specific assets or adaptations in its check. Keep the footer reachable from both modes without adding a slide or hiding the only notice in speaker notes.
- Verify the links and notices in the final portable package, then follow [site-footer.md](site-footer.md) to present the ready preview and obtain or reuse the user's exact-wording confirmation. Include the short rights note after the artifact links in the final response. When sharing was requested, identify any actual remaining rights issue affecting that action; do not add a separate legal-approval requirement where the terms and existing authorization already suffice.
