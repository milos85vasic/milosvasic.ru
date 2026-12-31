# Version log

One row per website release: version, date, tag, commit, upstreams carrying the tag. Rows are written
only from read-back evidence (`git ls-remote --tags`). The `VERSION` file must equal the newest tagged row
once released. Companion: `CHANGELOG.md`, `docs/RELEASING.md`.

Upstreams (from `Upstreams/*.sh`): `github` = `git@github.com:milos85vasic/milosvasic.ru.git`,
`gitflic` = `git@gitflic.ru:milosvasic/milosvasic-net-v-2.git`.

| Version | Date | Tag | Commit (tagged PR head; merge commit is added in the follow-up PR) | GitHub release | github | gitflic |
|---|---|---|---|---|---|---|
| 2.1.8 | 2026-12-31 | `v2.1.8` (annotated, tag object `764dd568aaab158686442d31a256870c4010f035`) | `3fd1596d072f4bb709dcb74c41cc0367578afe32` (PR #41 head); merge commit `a131774bda51bd699684c7b05a84bdf35bf6b4cd` | [v2.1.8](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.8), published 2026-12-31T20:20:14Z | main `a131774`, tag `v2.1.8^{}` `3fd1596d` (read back 2026-12-31) | main `a131774`, tag `v2.1.8^{}` `3fd1596d` (read back 2026-12-31) |
| 2.1.7 | 2026-12-29 | `v2.1.7` (annotated, tag object `fae1a7797abc67256b274fd92bcbf37c121dbfb4`) | `8a9cb98ce2c625aa9e131e5825c9285cb7c7917b` (PR #39 head); merge commit `958a87618018975c0571be6d235ddb326f130d9e` | [v2.1.7](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.7), published 2026-12-29T12:20:07Z | tag present (read back 2026-12-29) | tag present (read back 2026-12-29) |
| 2.1.6 | 2026-12-28 | `v2.1.6` (annotated, tag object `93adb00a655d9076e34e089cf29a4f6c4d2c78f0`) | `467e5a74e19e48b88d2a1a869ba570980de47aa8` (PR #37 head); merge commit `7c5c3cae658a352b1d8f50f50bf78cc3c0567377` | [v2.1.6](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.6), published 2026-12-28T23:27:00Z | tag present (read back 2026-12-28) | tag present (read back 2026-12-28) |
| 2.1.5 | 2026-12-28 | `v2.1.5` (annotated, tag object `8aa464a9f32a330d0a34e9e1c88daaf5804379ab`) | `906a26c6fe3ab5fe37c0fe4666ee41a783163eed` (PR #35 head); merge commit `300b2b0a14f38a976cc59fc4c265fafc99e2e0b5` | [v2.1.5](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.5), published 2026-12-28T04:43:44Z | tag present (read back 2026-12-28) | tag present (read back 2026-12-28) |
| 2.1.4 | 2026-12-28 | `v2.1.4` (annotated, tag object `51f9ac603799eb993015d055282c1bbfd2dbe2e6`) | `832eead30cffbfb7b25126b9628672e5bddf7e3f` (PR #33 head); merge commit `3b71d98ea189305b25c75f3fef3354d80c507c0d` | [v2.1.4](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.4), published 2026-12-28T00:36:05Z | tag present (read back 2026-12-28) | tag present (read back 2026-12-28) |
| 2.1.3 | 2026-12-27 | `v2.1.3` (annotated, tag object `e8abaeccbbb66663f1b95ad8f372a6f93a2d669d`) | `3ced8c45d0ee5ee470432f64438bfb09e376d9a3` (PR #31 head); merge commit `02d42fbb29f320e3c73e844b34f0cc6f71860b73` | [v2.1.3](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.3), published 2026-12-27T16:41:50Z | tag present (read back 2026-12-27) | tag present (read back 2026-12-27) |
| 2.1.2 | 2026-12-27 | `v2.1.2` (annotated, tag object `7c6b2505027e1939684c9ff6cabfd25d3e1cc948`) | `11b8f77084baa4cada6d5ba76413a906ba8f8972` (PR #29 head); merge commit `6bbdc8cf56259435424c5ed44fdd68e02cbd604f` | [v2.1.2](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.2), published 2026-12-27T09:37:22Z | tag present (read back 2026-12-27) | tag present (read back 2026-12-27) |
| 2.1.1 | 2026-12-26 | `v2.1.1` (annotated, tag object `9518dbe9b19726f4a6250fa107a285d6251fec42`) | `28fe6e0a5bf80a05a65d0d5aef0991b4750b0637` (PR #27 head); merge commit `82a19c14c2e9f923520555f41feaac299f1e9834` | [v2.1.1](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.1), published 2026-12-26T20:54:11Z | tag present (read back 2026-12-26) | tag present (read back 2026-12-26) |
| 2.1.0 | 2026-12-23 | `v2.1.0` (annotated, tag object `b2830a5ddf4f264e2ce0ddbf5ececfbe08567e98`) | `85323b83d00b11e13e013d01af13cfc0809cbc84` (PR #24 head); merge commit `6b09f0cb5e0044796e85b1e11d38eb3def1c3a49` | [v2.1.0](https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.0), published 2026-12-23T15:08:11Z | tag present (read back 2026-12-23) | tag present (read back 2026-12-23) |
| 2.0.0 | 2026-11-24 | `v2.0.0` (annotated) | `e8ea2b1` | exists (Latest at preparation time) | tag present | tag present (read back 2026-12-22) |

The tags `vasic-1.0.0-dev-0.0.N` on this repo are umbrella cascade tags, not site releases; ignore them for the footer.
