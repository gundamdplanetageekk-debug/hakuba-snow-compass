# 収益化・アフィリエイトの状況（Hakuba Snow Compass）

最終更新: 2026-12-02（オーナー報告にもとづく）。**状況が変わったら、このファイルを先に更新すること。**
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
| CJ × Agoda APAC | 稼働中（リンクID 17374359） | 宿泊リンクの送り先。維持する |
| CJ × Booking.com APAC | **審査待ち（Pending）** | Ad ID が空の間は Booking.com 専用ボタンを出さず、Agoda に振り替える。承認されるまで現状維持 |
| **Awin**（Publisher ID: 3174650） | ネットワーク登録完了。4サイトとも Promotional Spaces に追加登録済み | **まだ一切リンクを入れない**（下記ルール参照） |
| Awin × Trip.com（North America / EU / UK） | **提携申請済み・審査待ち（Pending）** | **リンクを入れない** |
| Amazon（US） | 未登録 | 入れない（タグは空のまま） |
| Google AdSense | 未申請 | `ADS.ENABLED` は false のまま（Gachapon Finderのみ該当） |

## 絶対ルール（自動実行のセッションも必ず守る）
1. **Awin のリンク（ディープリンク、短縮リンク、`awin1.com` などのトラッキングURL）、プレースホルダー、ダミーURLを、コード・データ・ページに入れない。** Awinの個別リンクはまだ発行されておらず、Trip.com の承認もまだ。承認完了の連絡が**オーナーから**あるまで待つ。
2. 承認の連絡が来たら、オーナーが渡したリンクだけを使う。自分でURLを組み立てたり、推測したりしない。
3. **Booking.com（CJ）が承認されるまでは、Agoda と Klook の既存の導線を維持する。** `booking` の Ad ID を空のままにする。
4. 収益用のID、リンク先URL、`SHOW_GUMROAD` などのスイッチを、勝手に変更しない（オーナーの許可がある場合だけ）。
5. このファイルのステータスは、オーナーからの報告か、承認・拒否のメールなど**確かな情報**があったときだけ更新する。推測で「承認済み」にしない。

## オーナーの未了タスク（TODO）
- [ ] Booking.com APAC（CJ）の承認 → 承認後に、ディープリンクのHTMLコード（Ad ID）を渡してもらう
- [ ] Awin × Trip.com の承認 → 承認後に、ディープリンクのコードを渡してもらう
- [ ] Search Console：3つの新ドメインの確認とサイトマップ送信（白馬は済み）
- [ ] Klookの管理画面で、各サイトの登録URLを新ドメインに更新
- [ ] AdSenseの申請（サイトが育ってから）
- [ ] 白馬：Viator / GetYourGuide の登録（現状は計測されないリンク）

## 変更履歴
- 2026-12-02: Awin（Publisher ID 3174650）の登録完了、4サイトをPromotional Spacesに追加。Trip.com（NA/EU/UK）は申請済み・審査待ち。CJ × Booking.com は審査待ちのまま。
