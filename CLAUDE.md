# Hakuba Snow Compass — 作業メモ（自動実行・手動実行の両方が読む）

- 収益化とアフィリエイトの最新の状況は **docs/AFFILIATE_STATUS.md** にある。収益リンクを触る前に、必ず読むこと。
- **Awin のリンク（プレースホルダー・ダミーURLも含む）は、オーナーから承認の連絡があるまで入れない。**
- **Booking.com（CJ）が承認されるまでは、Agoda と Klook の既存の導線を維持する。**
- 収益用のID・リンク先・スイッチは、オーナーの許可なしに変えない。
- このリポジトリは公開。鍵や個人情報、非公開のメモをコミットしない。
- オーナーへの報告は日本語、サイトの内容は自然な英語。
- **Agoda（CJ）のリンクID 17374359 は「Landing Page - Activities」用。宿泊検索のリンクとしては使わない。** 宿泊向けのディープリンク（白馬の宿一覧）は2026-12-08に発行済みで `CONFIG.LINKS.AGODA_HOTELS` に設置済み。それ以外のページ向けは、オーナーがCJで発行して渡すまで入れない（URLを推測で組み立てない）。CJのリンクは複数ドメイン（kqzyfj / jdoqocy / dpbolvw）で出るため、/go/ の許可ホストはその3つ。Agoda/ブランド名での検索連動型広告は禁止。
- **Airalo は見送り（Declined）。リンクを入れない。** eSIM・通信の案内は Klook（日本向けeSIM）で代用する。
- 掲載店舗の営業先の名前・連絡先は、このリポジトリに書かない（非公開の管理Docsで管理）。店舗から情報が来たら data/sponsors.json に追加する（写真は /img/partners/）。
- Google AdSense パブリッシャーID: **ca-pub-5430601809748856**（公開情報）。審査用スクリプトは各HTMLの `<head>`（go/・summer/go/・green-season/ のリダイレクトページを除く）、ads.txt はリポジトリ直下。`summer/index.html` の `ADS.ADSENSE_CLIENT`/`SLOT_ID` はオーナー管理（空のまま）。プライバシーポリシーにAdSense記載済み。

- **大晦日の記事** `guides/hakuba-new-year.html`（2026-12-24公開）: 12/28〜30 に八方・五竜の公式ページで変更や中止がないか再確認する。1/2 以降は「終了」と分かる書き出しに直し、トップ（index.html）のリンクを外す。翌年は12月上旬に新しい公式情報で更新する。
