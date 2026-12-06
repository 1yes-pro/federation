# Федеративное дополнение об обходе OAF-AC-1.0 к Mozilla Public License 2.0

Редакция 1.0, черновик 16.11.2026. Основной текст – русский; английский перевод ниже. Раскрывает закон 9
([laws/09-licenses.md](../../laws/09-licenses.md)).

## Часть 0. Статус дополнения

1. **Лицензия не меняется.** Код распространяется под Mozilla Public License 2.0 (MPL-2.0) без изменений. Дополнение –
   не часть MPL, не её изменённая версия (п. 10.3 MPL) и не условие лицензии по п. 2.1 MPL. Название лицензии
   остаётся «MPL-2.0».
2. **MPL выше.** Дополнение не ограничивает и не изменяет права получателя по MPL (п. 3.1, 3.2(b) MPL). Если пункт
   дополнения можно прочесть как такое ограничение, он в этой части не применяется, а MPL действует полностью.
3. **Из чего состоит.** Часть A – толкование: как правообладатель понимает термины MPL, когда код переводят,
   переписывают или преобразуют. Часть B – обязательства участника федерации перед автором по закону 9.6 (договор
   присоединения, статья 7 конституции); они связывают только участников и их аватаров. Часть C – обязанности
   аватара.
4. **Охват.** Дополнение касается только Contributions правообладателя, который его приложил. Чужие файлы под MPL в
   той же единице идут только по MPL.
5. **Версии.** Дополнение применяется и тогда, когда получатель выбрал последующую версию MPL (п. 10.2 MPL), и тогда,
   когда код получен по Secondary License (п. 3.3 MPL) – в пределах п. 2 выше.

## Часть A. Толкование

6. **Перевод – это Modification.** Перевод и порт программы на другой язык – переработка (ГК РФ ст. 1270 п. 2 пп. 9;
   Директива 2009/24/EC ст. 4(1)(b); 17 U.S.C. § 101 и § 106(2)). Файл на любом языке, который содержит перевод,
   порт или иную переработку любой части Covered Software, – «новый файл, который содержит Covered Software»
   (п. 1.10(b) MPL). Весь такой файл подпадает под MPL.
7. **Файл при переводе.** Единица копилефта – файл результата, а не файл источника:
   - один файл источника разнесён на несколько файлов результата – каждый из них под MPL;
   - несколько файлов источника собраны в один – он под MPL и несёт уведомления всех источников;
   - переведённая часть вставлена в файл с новым кодом – весь этот файл под MPL;
   - файл результата без переведённого выражения – отдельный файл Larger Work (п. 1.7, 3.3 MPL), его лицензию
     выбирает автор.
8. **Переписывание.** Если человеку или модели дали код, тесты или непубличную документацию единицы и результат
   воспроизводит их охраняемое выражение – текст, структуру, последовательность и организацию, имена, комментарии,
   тесты, – результат – Modification. Кто или что его написал, значения не имеет.
9. **Механические преобразования.** Смена имён, перестановка, разбиение и слияние, автоматический рефакторинг – это
   Modification (п. 1.10(a) MPL). Обфусцированный или минифицированный код – не Source Code Form (п. 1.13 MPL; FAQ
   Mozilla, вопрос 16): его распространение требует дать исходник по п. 3.2 MPL.
10. **Обучение модели.** MPL разрешает использовать код (п. 2.1), в том числе для обучения. Ответ модели, который
    воспроизводит или переводит Covered Software, – Modification по пп. 6–9.
11. **Авторство в переводе.** Уведомления из файлов источника (п. 3.4 MPL, Exhibit A) переносятся в каждый файл
    результата, где есть переведённое выражение. Рядом – строка «Перевод (порт) из `<путь>` версии `<версия>`».
    Notice Exhibit B, если он был у источника, переносится тоже.
12. **Что не обход.** Обходом не являются:
    - независимая реализация людьми и моделями, которым код, тесты и непубличную документацию не давали;
    - реализация публичных протоколов, интерфейсов, форматов и спецификаций;
    - использование идей, принципов, алгоритмов и методов (ГК РФ ст. 1259 п. 5; Директива ст. 1(2); 17 U.S.C.
      § 102(b));
    - действия, которые императивно разрешает закон: ГК РФ ст. 1280 (адаптация, изучение, декомпиляция для
      совместимости), Директива ст. 5–6, fair use (п. 2.6 MPL);
    - адаптация для работы у конкретного пользователя без распространения (ГК РФ ст. 1270 п. 2 пп. 9, ст. 1280 п. 1).

## Часть B. Обязательства участника федерации

13. **Лицензия на результат.** Участник, который распространяет результат по пп. 6–11, даёт на свои файлы
    результата MPL-2.0 (или, в случае п. 3.3 MPL, ещё и Secondary License) и сохраняет уведомления. Это расширяет
    права получателей, а не сужает их.
14. **Доступ.** Если участнику, его людям или моделям давали код, тесты или непубличную документацию единицы – во
    входе, в контексте, в файлах или для дообучения, – существенно схожие по выражению файлы результата считаются
    Modification, пока участник не докажет независимую разработку. Доказательство – журнал разделения: кто и какие
    материалы видел. «Чистая комната», где модель или человек видели код, чистой не считается. Обучение модели на
    общих публичных корпусах само по себе доступом не считается.
15. **Карта переноса.** Порт сопровождается файлом соответствия «файл источника → файлы результата» (например,
    `PORTING.md`). Карточка порта в реестре называет исходную единицу и лицензию MPL-2.0 в `license.components`.
16. **Без лишних ограничений.** Обязательства пп. 13–15 не ограничивают прав по MPL вне федерации и не касаются
    чужих Contributions. Участник не вправе использовать их, чтобы ограничить получателей файлов под MPL.
17. **Нарушение.** Порядок – закон 9.7: жалоба с доказательствами, снятие единицы, отзыв ключа аватара,
    возмещение. Прекращение прав по п. 5.1 MPL наступает только при нарушении самой MPL.

## Часть C. Обязанности аватара

18. Прежде чем читать, менять, переносить или вызывать код, аватар узнаёт по карточке лицензию и дополнение
    (закон 9.5).
19. Аватар не удаляет и не меняет по существу уведомления в исходниках (п. 3.4 MPL), включая Exhibit B.
20. Файл, куда аватар переносит код или его перевод, получает заголовок Exhibit A (или `SPDX-License-Identifier:
    MPL-2.0`) и уведомления источника по п. 11.
21. При переводе или порте аватар ведёт карту переноса (п. 15) и не выдаёт порт за независимую разработку.
22. Аватар не берётся за «чистую комнату», если код, тесты или непубличная документация единицы были у него во
    входе, и объясняет это человеку.
23. Если результат распространяют вне организации (п. 1.14 MPL), аватар проверяет, что исходники файлов под MPL
    доступны получателям (п. 3.1, 3.2 MPL).

---

# Federation Anti-Circumvention Rider OAF-AC-1.0 to the Mozilla Public License 2.0

Version 1.0, draft of 16 November 2026. The Russian text above prevails; this is a translation. Implements Law 9
([laws/09-licenses.md](../../laws/09-licenses.md)).

## Part 0. Status of the Rider

1. **The License is unchanged.** The code is distributed under the Mozilla Public License 2.0 (MPL-2.0) without
   changes. This Rider is not part of the MPL, not a modified version of it (MPL §10.3), and not a condition of the
   grant in MPL §2.1. The license name remains "MPL-2.0".
2. **The MPL prevails.** This Rider does not restrict or alter any recipient's rights under the MPL (MPL §3.1,
   §3.2(b)). Where any clause of this Rider could be read as such a restriction, it does not apply to that extent
   and the MPL applies in full.
3. **Structure.** Part A is an interpretation: how the copyright holder reads the MPL's terms when code is
   translated, rewritten or transformed. Part B sets out the obligations of a federation participant towards the
   author under Law 9.6 (an accession contract, Article 7 of the Constitution); they bind only participants and
   their avatars. Part C sets out the avatar's duties.
4. **Scope.** This Rider covers only the Contributions of the copyright holder who attached it. Third-party MPL
   files in the same unit are governed by the MPL alone.
5. **Versions.** This Rider also applies where the recipient has chosen a later version of the MPL (MPL §10.2) or
   received the code under a Secondary License (MPL §3.3), within the limits of clause 2.

## Part A. Interpretation

6. **Translation is a Modification.** Translating or porting a program into another language is an adaptation
   (Russian Civil Code Art. 1270(2)(9); Directive 2009/24/EC Art. 4(1)(b); 17 U.S.C. §101 and §106(2)). A file in
   any language that contains a translation, port or other adaptation of any part of the Covered Software is a "new
   file that contains Covered Software" (MPL §1.10(b)). That entire file is covered by the MPL.
7. **What a "file" is in a translation.** The unit of copyleft is the resulting file, not the source file:
   - one source file split into several resulting files: each of them is under the MPL;
   - several source files merged into one: it is under the MPL and carries the notices of all sources;
   - a translated part inserted into a file with new code: the whole file is under the MPL;
   - a resulting file with no translated expression is a separate file of a Larger Work (MPL §1.7, §3.3); its
     author chooses its license.
8. **Rewriting.** If a human or a model was given the unit's code, tests or non-public documentation, and the
   result reproduces their protected expression (text, structure, sequence and organisation, names, comments,
   tests), the result is a Modification, regardless of who or what wrote it.
9. **Mechanical transformations.** Renaming, reordering, splitting and merging, and automated refactoring are
   Modifications (MPL §1.10(a)). Obfuscated or minified code is not Source Code Form (MPL §1.13; Mozilla FAQ,
   question 16); distributing it requires making the source available under MPL §3.2.
10. **Model training.** The MPL permits use of the code (§2.1), including for training. A model output that
    reproduces or translates Covered Software is a Modification under clauses 6–9.
11. **Attribution in translations.** Notices from source files (MPL §3.4, Exhibit A) are carried into every
    resulting file that contains translated expression, together with a line "Translated (ported) from `<path>`,
    version `<version>`". An Exhibit B notice on the source is carried over as well.
12. **What is not circumvention:**
    - independent implementation by people and models who were not given the code, tests or non-public
      documentation;
    - implementing public protocols, interfaces, formats and specifications;
    - using ideas, principles, algorithms and methods (Russian Civil Code Art. 1259(5); Directive Art. 1(2);
      17 U.S.C. §102(b));
    - acts mandatorily permitted by law: Russian Civil Code Art. 1280 (adaptation, study, decompilation for
      interoperability), Directive Arts. 5–6, fair use (MPL §2.6);
    - adaptation for operation at a particular user's site without distribution (Russian Civil Code
      Art. 1270(2)(9), Art. 1280(1)).

## Part B. Obligations of a federation participant

13. **License for the result.** A participant who distributes a result described in clauses 6–11 licenses its
    resulting files under MPL-2.0 (or, where MPL §3.3 applies, additionally under the Secondary License) and keeps
    the notices. This expands recipients' rights; it does not narrow them.
14. **Access.** If the participant, its people or its models were given the unit's code, tests or non-public
    documentation (as input, in context, as files or for fine-tuning), resulting files substantially similar in
    expression are treated as Modifications unless the participant proves independent development. The proof is a
    separation log: who saw which materials. A "clean room" where a model or a human saw the code is not clean.
    Training a model on general public corpora is not, by itself, access.
15. **Porting map.** A port comes with a mapping "source file → resulting files" (for example, `PORTING.md`). The
    port's registry card names the original unit and MPL-2.0 in `license.components`.
16. **No extra restrictions.** Obligations in clauses 13–15 do not restrict MPL rights outside the federation and
    do not cover third-party Contributions. A participant may not use them to restrict recipients of MPL files.
17. **Breach.** The procedure is Law 9.7: a complaint with evidence, delisting of the unit, revocation of the
    avatar's key, damages. Termination under MPL §5.1 occurs only if the MPL itself is breached.

## Part C. Avatar duties

18. Before reading, modifying, porting or calling code, the avatar checks the license and the Rider on the unit's
    card (Law 9.5).
19. The avatar does not remove or materially alter notices in source files (MPL §3.4), including Exhibit B.
20. A file into which the avatar moves code or its translation gets the Exhibit A header (or
    `SPDX-License-Identifier: MPL-2.0`) and the source notices under clause 11.
21. When translating or porting, the avatar keeps the porting map (clause 15) and does not present the port as an
    independent development.
22. The avatar does not take on a "clean room" task if the unit's code, tests or non-public documentation were in
    its input, and explains this to the human.
23. If the result is distributed outside the organisation (MPL §1.14), the avatar checks that the source of the
    MPL files is available to recipients (MPL §3.1, §3.2).
