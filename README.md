# Same City, New Lines

Hamamatsu changed seven wards to three on 1 January 2024. A reporter comparing the monthly registers can get a plausible gain of 35,141 in Chuo by matching each former ward to one successor. Reconstructing the seven towns of Mikatahara on the new boundaries gives a loss of 355. Both methods preserve the December city total.

## Reproduce the comparison

1. Open `index.html` locally in a modern browser with JavaScript enabled. No account, server, API or build step is needed.
2. Select **Residents** and **Ward only**. This deliberately assigns all of former Kita to Hamana. Watch the striped band.
3. Select **Seven-town split**. Check the December baseline of 608,000 against 607,645 on 1 January. Select **Households** to repeat the comparison with a second measure.
4. Expand the code table or download the two files. The CSV holds 12 comparisons across two scenarios, two measures and three wards. The JSON-LD describes the eight actual December allocations. Each has a source and target e-Stat record, two counts, a part label and provenance. The local vocabulary uses the prefix `urn:hamamatsu:ward-bridge:v1:` as a study identifier.
5. With Python 3.9+ in this folder, run the first command below. Put the two optional downloads in this folder for the second command.

```sh
python3 -B verify.py
python3 -B verify.py --csv hamamatsu-comparison.csv --bridge hamamatsu-bridge.jsonld
```

The checker reconstructs Hamana by subtraction from the city total independently of the interface. It rejects a missing town, a duplicate name and a one-person error. With the exports, it checks each ward and each source-to-target assignment. It deliberately reroutes Mikatahara in memory to show why checking the city total alone fails. This checks the structure and values used here. It does not validate all possible JSON-LD documents or automatically transcribe the source PDFs.

## Evidence and arithmetic

All counts are registrations on the first day of each month. December is the source period for every allocation. The January town observations serve as a separate cross-check. No personal records, estimates of migration or causal claims are involved.

| January ward | December residents recast | January residents | Change | Household change |
|---|---:|---:|---:|---:|
| Chuo | 608,000 | 607,645 | −355 | −59 |
| Hamana | 155,927 | 155,846 | −81 | +17 |
| Tenryu | 25,551 | 25,494 | −57 | −17 |
| City | 789,478 | 788,985 | −493 | −59 |

- Naka, Higashi, Nishi and Minami sum to 572,504. Add 35,496 from the seven towns for Chuo.
- Kita's 91,674 less 35,496 leaves 56,178. Add Hamakita's 99,749 for Hamana.
- Tenryu's boundary stays fixed while its municipal code changes from 22137 to 22140.
- The shortcut is a hypothetical failure mode. The analysis makes no allegation about how the city computed its published counts. The units refer to registered residents and households. Coverage is limited to this one boundary change.

## Sources

Derived calculations use numerical observations and place identifiers. No city PDF, source layout, image or logo is bundled. Source documents remain with their providers.

- Hamamatsu City [December 2023 register, pp. 1 and 7](https://www.city.hamamatsu.shizuoka.jp/documents/89116/setaisu-jinkousu_area_r05-12.pdf) and [January 2024 register, pp. 1 and 5](https://www.city.hamamatsu.shizuoka.jp/documents/89116/setaisu-jinkousu_area_r06-01.pdf). [Monthly series](https://www.city.hamamatsu.shizuoka.jp/gyousei/library/1_jinkou-setai/005_kubetsu.html).
- Hamamatsu City [boundary guide](https://www.city.hamamatsu.shizuoka.jp/ksh/guidebook/guidebook/1change-01.html) and [English district list](https://www.city.hamamatsu.shizuoka.jp/documents/156301/01cover.pdf).
- Japan e-Stat [Kita](https://www.e-stat.go.jp/municipalities/cities/absorption-separation-of-municipalities/22135) and [Tenryu](https://www.e-stat.go.jp/municipalities/cities/absorption-separation-of-municipalities/22137) municipal changes, linked to the three successor records. [Terms](https://www.e-stat.go.jp/terms-of-use). This independent analysis has no government endorsement.

## Credits and rights

estona815 commissioned this project. OpenAI Codex selected the case, prepared the analysis, implemented the interface, drafted the text and ran the checks. No human field research or third-party adoption is claimed.

On authorized public release, original code is offered under the [MIT License](https://opensource.org/license/mit) and original explanatory text under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) to the extent rights exist. Attribute “Same City, New Lines, estona815, with OpenAI Codex” and indicate changes. This does not license any third-party material. The private review copy grants no additional publication permissions.
