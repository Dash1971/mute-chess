# Verified release history

This page links confirmed deployment records, not every merge. `main` can be
ahead of the site. To identify the serving release, check the site's
`X-NoSweat-Revision` header; the authorized operator also checks active
`RELEASE.json`, its native commit/tree and matching verification.

| Observed deployment | Mute main | Native fork | Upstream base | Headline and evidence |
| --- | --- | --- | --- | --- |
| December 8, 2026 | `865ca231e647eedebde0054d1f6a7ac0ed45990c` | `de0768a6573751e32ade1f230b32840f9346dac1` | `c24d8ea79fbfbbb257c93ba89c1ff5e8a334daaa` | Shared EC/OBF classifier and upstream sync; [verified deployment and maintenance record](records/release-2026-12-08.md) |
| December 6, 2026 | `e7d70bd86f87059ca800c50e8f0567cfe94afc03` | `236891dc6785f8e0eb268f3cba254fb4596910a9` | `22180fa12c0a03e872ab33f3aba93df1eede22dc` | Book opening classifications, clickable counts and reference tan; [verified deployment record](records/release-2026-12-06.md) |
| December 5, 2026 | `94fd3106c2ed81bdd9ba1279bccea33194c4a90e` | `238309ebd0766a7b716d4fbb7ac87dd7de79c62a` | `22180fa12c0a03e872ab33f3aba93df1eede22dc` | Bot presence and stale game-room cleanup; [verified deployment record](records/release-2026-12-05.md) |
| December 4, 2026 | `1178880584257182aab40cceb3b91932af2cbfd0` | `238309ebd0766a7b716d4fbb7ac87dd7de79c62a` | `22180fa12c0a03e872ab33f3aba93df1eede22dc` | DOMPurify 3.4.18; [verified deployment record](records/release-2026-12-04.md) |
| December 3, 2026 | `c52c007ad71a5afeca071d517363eba299ad5bc7` | `4cf6d0a2cd6006e4746c89cfb3b9d0066029dc72` | `22180fa12c0a03e872ab33f3aba93df1eede22dc` | Translation parser 5.12.1 and test-only adapter WebSocket dependency 8.23.0; [verified deployment record](records/release-2026-12-03.md) |
| December 2, 2026 | `9628da7546bcd80d0a85589bc06fb24ded25212c` | `ce26f4a410b862ad21bd74e85588bd31e6babc90` | `22180fa12c0a03e872ab33f3aba93df1eede22dc` | Upstream sync, focused #423 cleanup and installed OS inventory reconciliation; [verified deployment record](records/release-2026-12-02.md) |
| November 30, 2026 | `2a285541a8b47e6a76dba1581d1e1fe15815f1b1` | `32eb48940ef581630c758e1bd94d5c6fc6ca8a63` | `b071608bc4ce71b31cda36ffa493100e3dc3580f` | Lichess timing ranges with frozen-policy compatibility; [verified deployment record](records/release-2026-11-30.md) |
| November 29, 2026 | `95ed7c9ab634b3b380f86d5ade25559a5a62da36` | `32eb48940ef581630c758e1bd94d5c6fc6ca8a63` | `b071608bc4ce71b31cda36ffa493100e3dc3580f` | Maia chart/Lab selection and broadcast image field guard; [verified deployment record](records/release-2026-11-29.md) |
| November 26, 2026 | `729fd722695e334b786715b1bbebbfaf712babe0` | `f042367d18dac287dbfde5f9d20a0be088b3a11a` | `b071608bc4ce71b31cda36ffa493100e3dc3580f` | US English and lobby/Racer/SRI guards; [verified deployment record](records/release-2026-11-26.md) |
| November 23, 2026; still active when read November 24 | `bc226308e6b7c77801dc3d120b5b34872a8fa0c9` | `a372615f8a1fe3f6d48ba60913c44d7b6b40da48` | `b071608bc4ce71b31cda36ffa493100e3dc3580f` | Chat-timeout and structured-data fixes; [deployment receipt](https://github.com/Dash1971/mute-chess/pull/382), [read-only evidence](records/documentation-review-evidence-2026-11-24.md) |

This is the start of the indexed history, not a claim that older releases never
existed. Historical receipts remain in their original records and the verified
archive; dates and source identities must not be reconstructed from merge times.
Add an entry only after an actual deployment and link its evidence. Documentation
PRs do not get application-release entries. No new release automation or GitHub
release-publication process is introduced.
