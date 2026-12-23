# 収益化・アフィリエイトの状況（Hakuba Snow Compass）

最終更新: 2026-12-08（オーナー報告にもとづく）。**状況が変わったら、このファイルを先に更新すること。**
このリポジトリは公開です。ここにはIDとステータスだけを書き、鍵・パスワード・個人情報は書かない。

## このサイト
- URL: https://hakubacompass.com
- CJ プロパティID（PID）: 101944765
- Klook AID: 145406（Klookは白馬・Inked Onsen・Tattoo Staysが145406を共用、Gachapon Finderのみ145487）

## 4サイト共通のID
| サイト | URL | CJ PID |
|---|---|---|
| Hakuba Snow Compass | https://hakubacompass.com | 101944765 |
| Inked Onsen | https://onsen.japantravellabs.com | 101947243 |
| Gachapon Finder | https://gacha.japantravellabs.com | 101947244 |
| Tattoo Stays | https://stays.japantravellabs.com | 101948333 |

## ネットワーク別のステータス
| ネットワーク / 広告主 | 状態 | コードでの扱い |
|---|---|---|
| Klook | 稼働中 | `affiliate.klook.com/redirect?aid=…&k_site=…` 形式。維持する |
| CJ × Agoda APAC（広告主ID 7538034） | **正式承認済み（Approved）**。報酬率4〜5%（月間の宿泊完了件数に応じたティア制）、クッキー1日 | 取得済みURL `https://www.kqzyfj.com/click-101944765-17374359`。**リンクID 17374359 は「Landing Page - Activities」用**（宿泊検索ではない）。そのため現在は「Tours & activities on Agoda」というラベルで使う。**宿泊向けディープリンクは発行済み（2026-12-08）**: `https://www.dpbolvw.net/click-101944765-17374359?url=…agoda.com/city/hakuba-jp.html`（`CONFIG.LINKS.AGODA_HOTELS`、`/go/agoda-hotels.html`）。他の宿泊先ページ用リンクは、オーナーがCJで発行して渡すまで入れない（URLを自分で組み立てない）。**Agoda/ブランド名での検索連動型広告（ブランド入札）は禁止** |
| Airalo（Impact） | **見送り（Declined）**。サイト成長後に再申請予定 | Airaloのリンクは入れない。通信・eSIMの案内が必要なら既存のKlook（日本向けeSIM商品）で代用する |
| CJ × Booking.com APAC | **審査待ち（Pending）** | Ad ID が空の間は Booking.com 専用ボタンを出さず、Agoda に振り替える。承認されるまで現状維持 |
| **Awin**（Publisher ID: 3174650） | ネットワーク登録完了。4サイトとも Promotional Spaces に追加登録済み | **まだ一切リンクを入れない**（下記ルール参照） |
| Awin × Trip.com（North America / EU / UK） | **提携申請済み・審査待ち（Pending）** | **リンクを入れない** |
| **Viator** | **承認済み**（2026-11-27）。PID: P00334603 / mcid 42383（公開されるID） | 管理画面のリンク作成ツールで発行したものだけを使う（2026-12-23、オーナーの許可で設置）: 松本城＋そば打ち（9582P256, hsc-matsumoto）、スノーモンキー（5656783P2, hsc-snowmonkey）、相撲ショー（293458P115, hsc-sumo）。**検索結果ページへのリンクは使わない**（「hakuba backcountry」はアメリカのツアーが出る） |
| **GetYourGuide** | **登録済み**（2026-12-23）。Partner ID: YFZGV55（公開されるID） | オーナーが管理画面で発行したリンクだけを使う: かんじき体験（t1123720, hsc-kanjiki）。検索結果ページへのリンクは使わない |
| Amazon（US） | 未登録 | 入れない（タグは空のまま） |
| Google AdSense | 未申請 | `ADS.ENABLED` は false のまま（Gachapon Finderのみ該当） |

## 絶対ルール（自動実行のセッションも必ず守る）
1. **Awin のリンク（ディープリンク、短縮リンク、`awin1.com` などのトラッキングURL）、プレースホルダー、ダミーURLを、コード・データ・ページに入れない。** Awinの個別リンクはまだ発行されておらず、Trip.com の承認もまだ。承認完了の連絡が**オーナーから**あるまで待つ。
2. 承認の連絡が来たら、オーナーが渡したリンクだけを使う。自分でURLを組み立てたり、推測したりしない。
3. **Booking.com（CJ）が承認されるまでは、Agoda と Klook の既存の導線を維持する。** `booking` の Ad ID を空のままにする。
4. 収益用のID、リンク先URL、`SHOW_GUMROAD` などのスイッチを、勝手に変更しない（オーナーの許可がある場合だけ）。
5. このファイルのステータスは、オーナーからの報告か、承認・拒否のメールなど**確かな情報**があったときだけ更新する。推測で「承認済み」にしない。

## オーナーの未了タスク（TODO）
- [x] Agoda：宿泊向けディープリンク（白馬）を発行して設置済み（2026-12-08）。必要なら、白馬のアクティビティ検索ページ向けも追加発行
- [ ] Booking.com APAC（CJ）の承認 → 承認後に、ディープリンクのHTMLコード（Ad ID）を渡してもらう
- [ ] Awin × Trip.com の承認 → 承認後に、ディープリンクのコードを渡してもらう
- [ ] Search Console：3つの新ドメインの確認とサイトマップ送信（白馬は済み）
- [ ] Klookの管理画面で、各サイトの登録URLを新ドメインに更新
- [ ] AdSenseの申請（サイトが育ってから）
- [x] 白馬：Viator の計測リンクを設置（2026-12-23）
- [x] 白馬：GetYourGuide に登録し、計測リンクを設置（2026-12-23）

## 変更履歴
- 2026-12-23: GetYourGuide のかんじき体験リンクを設置（休養日ガイド、アプリのBC画面）。計測されない検索リンクを削除。
- 2026-12-23: 積雪レポート（/snow-report）とシーズン終了日ガイドに、既存のKlook（レンタル、五竜・47リフト券）とAgoda（白馬の宿）のリンクを設置。新しいIDはなし。
- 2026-12-23: Viator の計測リンク3本を設置。誤った内容が出ていた Viator の検索リンクを削除。
- 2026-12-08: Agoda宿泊ディープリンク（白馬の宿一覧）を設置。アプリの「Sort your day」に「Compare hotel prices on Agoda」、「Where to stay」記事にCTAを追加。/go/agoda-hotels.html を新設、許可ホストに dpbolvw.net を追加（CJの別ドメイン）。
- 2026-12-03: CJ × Agoda APAC が正式承認（4〜5%、1日クッキー、ブランド入札禁止）。リンクID 17374359 は Activities 用と判明。Airalo は見送り（Declined）。飲食店の無料掲載の営業を開始（詳細は非公開の管理Docsで管理。このリポジトリには店名・連絡先を書かない）。
- 2026-12-02: Awin（Publisher ID 3174650）の登録完了、4サイトをPromotional Spacesに追加。Trip.com（NA/EU/UK）は申請済み・審査待ち。CJ × Booking.com は審査待ちのまま。
