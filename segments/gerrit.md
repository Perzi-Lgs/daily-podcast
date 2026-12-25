---
title: Code review
collect: [python3, gerrit.py]
---
The collected data comes from read-only Gerrit queries. It has three sections: the listener's open changes, the open changes where the listener is a reviewer, and the listener's changes merged in the window. Each change lists its votes on the current patch set and its review messages from the window. The listener's Gerrit user is in the data header.

Report:
- each open change of the listener with its current votes, and the review comments it got in the window,
- each change where the listener is a reviewer and has not voted on the current patch set, as an action item,
- each change of the listener merged in the window,
- first, any change with a Code-Review of -1 or -2, or a CI label (Verified, Build, Quality, Integration) at -1 or below, and why when a message says so.

Name each change by its number and subject, and link its url. Skip CI bot messages that only say a build passed.
