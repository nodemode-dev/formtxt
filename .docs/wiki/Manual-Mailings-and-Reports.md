# Manual: Mailings, Reports, Macros and Add-ins

## Mail merge

The Mailings tab (Create, Start Mail Merge, Write & Insert Fields, Preview Results, Finish) and Tools > Mail merge.

1. **Choose the data**: Choose mail merge data file (a CSV file or an Excel sheet), Type a new recipient list, paste rows, or a **database file**: pick a SQLite file, a table and one SELECT (Set mail merge database query). The database is opened read-only and the query is kept with the document, so Refresh mail merge data reads it again.
2. **Write**: Insert merge field where a value goes; Address block and Greeting line insert the usual pieces. Highlight merge fields shows them.
3. **Preview**: Preview merge results steps through the records.
4. **Finish**: Finish and merge makes one document per record.

### List reports

Mark a table row with **Repeat row for each record**, then finish the merge as a list to get one document with a row per record. Group it by a column for a page per group, and give a merge field a total (sum, count, average, minimum or maximum) from the Total menu.

### Reports without the window

From a terminal, `./formtxt report run template=<id> db=/path/orders.db sql="select * from order_items" out=/path/invoice.pdf` merges a template with a database query and writes a PDF, `.docx` or `.ftxt`. Because it saves a file, the window asks first, naming the exact file; an existing file is kept unless you add `overwrite=true`, and replacing one is asked every time.

## Envelopes and labels

Mailings > Envelopes and Labels (also Tools > Envelope and Labels) lay out addresses on an envelope or a sheet of labels.

## Placeholders and variables

Mailings > Placeholder, Fill In Placeholders and Variable work with fill-in-the-blank documents: placeholders are filled in one dialog, and variables hold values that fields show throughout the document.

## Macros

Tools > Macros: Macros (the list), Record macro, Stop recording, Run macro, Run script. A step macro records the commands you run and plays them back. Macros cannot run the commands only you may run: the terminal and agent panel, cloud storage, and setting or removing a document's password.

## Add-ins and voice commands

Tools > Add-ins opens the add-ins window (also the Home tab's Add-ins). Add-ins run in a sandbox and use the same commands as the menus, with the same limits as macros. Tools > Voice commands lets you run commands by speaking.

## Related

[[User-Manual]] · [[Manual-AI-and-Agents]] · [[Manual-Documents-and-Files]]
