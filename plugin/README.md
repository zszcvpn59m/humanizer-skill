# Humanizer plugin

This plugin adds one skill, `humanizer`, to Claude Code. Ask Claude to humanize a text, to make it sound less like AI or less stiff, or to explain why a text sounds like AI, in English, German or Swiss Standard German. The skill first lists what the text asserts and locks it, then rewrites an AI draft in the words its writer would use with that reader, or gives a text the writer wrote a light edit that keeps their voice. Two standard-library Python scripts measure the text against human reference texts and check that no figure, name, citation or hedge was lost. The result comes back with a few questions for the writer.

Install it inside a Claude Code session (version 2.1.275 or later) with:

```
/plugin install humanizer --marketplace zszcvpn59m/humanizer-skill
```

Other ways to install, test results and limits are in the [README at the repository root](../README.md). License: MIT.
