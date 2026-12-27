---
name: save-in-raw
description: Save user-provided or website-copied text as an untouched, date-stamped raw file. Route account-website pastes to the account's website_test_paste folder. Use when the user asks to save text in raw, save a raw page snapshot, or preserve content for later processing.
---

# Save Text in Raw

Save the requested text without categorizing, summarizing, or transforming it. This includes copied webpage text such as account pages, statements, receipts, and other portal exports.

## Destination

Choose the project-relative destination from the content:

- If the text was copied from a financial account website, use that account's `website_test_paste/` subfolder under `data/00-ziegler-wiki-raw/accounts/`. For example, USAA Visa website text belongs in `data/00-ziegler-wiki-raw/accounts/usaa-visa/website_test_paste/`.
- Keep downloaded source files such as PDFs and CSVs in the account folder or its existing subfolders; `website_test_paste/` is for text copied from a website.
- For other text that clearly belongs to an existing subject directory under `data/00-ziegler-wiki-raw/`, use that directory.
- If no existing subject directory fits, use `data/00-ziegler-wiki-raw/text/`.

Create the selected directory if it does not exist. Keep raw text under `data/00-ziegler-wiki-raw/`, not `data/10-categorized-files/`, because raw content is an input to later organization and indexing.

## Filename

Name each file:

`YYYY-MM-DD-<descriptive-slug>.txt`

- Use the current local date unless the user explicitly supplies a different date for the content.
- Derive a short lowercase hyphenated slug from the content or its title, including the subject and content type when useful. For the example above, use a slug such as `usaa-visa-account-page`.
- Use `.txt` for copied or pasted plain text. Use another extension only when the user explicitly provides content in that format.
- If the filename already exists, append `-2`, `-3`, and so on. Never overwrite an existing raw file.

## Content and write behavior

- Preserve the supplied text exactly, including Markdown, line breaks, URLs, and code blocks.
- Do not add front matter, a summary, category labels, or a generated preamble.
- Use `apply_patch` to create the file.
- After saving, report the created path as a clickable local file link.

Do not update categorized files or other indexes as part of this skill.
