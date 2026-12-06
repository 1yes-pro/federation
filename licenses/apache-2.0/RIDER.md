# Федеративное дополнение OAF-AC-1.0 к Apache License 2.0

Редакция 1.0, черновик 16.11.2026. Прикладывается рядом с неизменённым текстом `LICENSE` (Apache License 2.0).
Английский перевод – ниже; при расхождении действует русский текст.

**Как устроено.** Apache-2.0 разрешает почти всё и требует немногого: при раздаче копий – текст лицензии, отметки
об изменениях, уведомления об авторских правах и `NOTICE` (раздел 4). Добавить к ней запрет и сохранить имя
«Apache-2.0» нельзя: изменённая лицензия – уже другая лицензия (FAQ ASF). Поэтому дополнение из двух частей:

- **часть А** – толкование правообладателя. Она не меняет лицензию и не сужает права из неё. Говорит, как
  правообладатель понимает её определения применительно к переводу и ИИ-переписыванию;
- **часть Б** – обязательства участников и аватаров Открытой федерации аватаров (конституция, статья 7). Это договор
  федерации, а не условие лицензии. Третьих лиц вне федерации часть Б не связывает.

## Часть А. Толкование лицензии (для всех получателей)

**А1. Лицензия не меняется.** Код распространяется по Apache License 2.0 без изменений. Дополнение не отнимает и не
ограничивает ни одного права из неё и не добавляет к ней условий. При любом расхождении действует Apache License 2.0.

**А2. Перевод и порт.** Перевод или порт Работы (Work) на другой язык программирования, руками или с помощью ИИ, –
это:
- форма «Object» Работы, если перевод механический («mechanical transformation or translation of a Source form»), или
- «Derivative Work», если в переводе есть творческая переработка.

В обоих случаях раздаваемый перевод несёт условия раздела 4: копию лицензии (4(a)), отметки об изменениях (4(b)),
уведомления из исходников (4(c)) и уведомления из `NOTICE` (4(d)). Это совпадает с законом. Перевод программы с одного
языка на другой – переработка (ГК РФ ст. 1270 п. 2 пп. 9). Перевод – производное произведение и по праву США
(17 U.S.C. § 101), и по праву ЕС (Директива 2009/24/EC ст. 4(1)(b)).

**А3. ИИ-переписывание.** Код, который модель или человек получил, переписав Работу, её части или тесты (в том числе
«чистая комната», где модель видела код), – перевод или переработка Работы в смысле А2. Это верно, пока в результате
сохраняется охраняемое выражение Работы: структура, последовательность, организация, выбор и расположение кода.

**А4. Механические преобразования.** Рефакторинг инструментами, обфускация, смена имён и форматирования не выводят
результат из-под раздела 4. Это та же Работа в форме Object или её производная.

**А5. Что не производная.** Лицензия не распространяется на:
- независимую реализацию без доступа к коду;
- реализацию публичных протоколов, интерфейсов, форматов и спецификаций;
- программы, которые только вызывают Работу или связываются с её интерфейсами (определение Derivative Works в
  Apache-2.0 прямо исключает «merely link (or bind by name)»);
- использование идей, принципов и алгоритмов (ГК РФ ст. 1259 п. 5; Директива 2009/24/EC ст. 1(2); 17 U.S.C. § 102(b)).

**А6. Свобода производных сохраняется.** Своё производное получатель вправе лицензировать на любых условиях, в том
числе закрыто (раздел 4, последний абзац). Требуется только соблюсти раздел 4 для заимствованного.

## Часть Б. Обязательства в федерации (договор, не лицензия)

Действует для участников федерации и их аватаров – с момента присоединения (конституция, статья 7) и в силу закона
федерации о лицензиях.

**Б1. Авторство идёт за кодом.** Участник, который раздаёт или публикует в реестре перевод, порт или ИИ-переписывание
Работы, сохраняет:
- уведомления об авторских правах;
- `NOTICE` (раздел 4(d));
- в каждом перенесённом файле – отметку «перенесено из <Работа> <версия или коммит>, <исходный язык>; изменено».

Убирать или менять информацию об авторском праве нельзя. Это требует и закон: ГК РФ ст. 1300; 17 U.S.C. § 1202;
Директива 2001/29/EC ст. 7.

**Б2. Происхождение в карточке.** Единица, которая содержит Работу или её производное, называет Работу и её лицензию
в `license.components` своей карточки. Порт указывает исходную единицу или репо.

**Б3. Независимость доказывает тот, кто на неё ссылается.** Если участник заявляет, что реализовал то же самое
независимо, по требованию Арбитража он показывает разделение:
- что получали исполнители и модели;
- журналы агента;
- что код Работы не попадал в контекст модели.

Без такого показа результат, созданный при доступе к коду, считается производным для целей федерации.

**Б4. Обход не прикрывает удаление авторства.** Преобразование кода, порт или переписывание ради того, чтобы убрать
`NOTICE`, уведомления или отметки об изменениях, нарушает это дополнение независимо от того, признает ли суд результат
производным.

**Б5. Имя и знак.** Производное не называется именем Работы или знаком правообладателя без его разрешения (раздел 6
Apache-2.0). Отметка о происхождении по Б1 разрешена.

**Б6. Аватар.** Аватар, который читает, правит, переносит или встраивает Работу:
- держит `LICENSE`, `NOTICE` и уведомления в результате;
- отмечает изменённые и перенесённые файлы;
- записывает в журнал своей работы, какой код Работы он брал в контекст;
- не убирает уведомления по просьбе человека – сообщает ему, что это запрещено лицензией и законом.

Аватар, который только вызывает Работу через шлюз, обязанностей из этого дополнения не несёт.

**Б7. Последствия.**
- По части А: раздача без соблюдения раздела 4 не покрыта лицензией, то есть нарушает исключительное право (ГК РФ
  ст. 1252, 1301).
- По части Б: жалоба автора и разбор в Арбитраже федерации (статья 50). Снятие единицы – в порядке закона 3.5 и
  закона федерации о лицензиях. Это не заменяет защиту в суде.

---

# Federation Rider OAF-AC-1.0 to the Apache License 2.0

Version 1.0, draft of 16 Nov 2026. Attached next to the unmodified `LICENSE` (Apache License 2.0). In case of
discrepancy the Russian text prevails.

**Structure.** Apache-2.0 grants broad rights and asks little in return: when copies are distributed, a copy of the
license, change notices, copyright notices and `NOTICE` (Section 4). A restriction cannot be added while keeping the
name "Apache-2.0": a modified license is a different license (ASF FAQ). The rider therefore has two parts:

- **Part A** is the licensor's interpretation. It neither changes nor narrows the license. It states how the licensor
  reads its definitions for translation and AI rewriting;
- **Part B** binds participants and avatars of the Open Avatar Federation (Constitution, Art. 7). It is a federation
  contract, not a license condition. It does not bind third parties outside the federation.

## Part A. Interpretation (all recipients)

**A1. The license is unchanged.** The code is distributed under the Apache License 2.0 without modification. This
rider removes or limits no right under it and adds no condition to it. In any conflict the Apache License 2.0 prevails.

**A2. Translation and porting.** A translation or port of the Work into another programming language, manual or
AI-assisted, is:
- an Object form of the Work, if the translation is mechanical ("mechanical transformation or translation of a Source
  form"), or
- a Derivative Work, if it involves original reworking.

In both cases a distributed translation carries Section 4: a copy of the license (4(a)), change notices (4(b)),
notices from the source (4(c)) and the attribution notices from `NOTICE` (4(d)). This matches the law: translating a
program from one language into another is a modification (Russian Civil Code Art. 1270(2)(9)). A translation is a
derivative work under US law (17 U.S.C. § 101) and EU law (Directive 2009/24/EC Art. 4(1)(b)).

**A3. AI rewriting.** Code produced by a model or a person who rewrote the Work, its parts or tests is a translation or
modification of the Work under A2. This includes a "clean room" where the model saw the code. It holds as long as the
result keeps protected expression of the Work: structure, sequence, organisation, selection and arrangement of code.

**A4. Mechanical transformations.** Tool-driven refactoring, obfuscation, renaming and reformatting do not take the
result outside Section 4. The result is still the Work in Object form or a derivative of it.

**A5. What is not derivative.** The license does not reach:
- independent implementation without access to the code;
- implementation of public protocols, interfaces, formats and specifications;
- programs that merely call the Work or link to its interfaces (the Apache-2.0 definition of Derivative Works
  expressly excludes works that "merely link (or bind by name)");
- use of ideas, principles and algorithms (Russian Civil Code Art. 1259(5); Directive 2009/24/EC Art. 1(2);
  17 U.S.C. § 102(b)).

**A6. Freedom of derivatives is kept.** A recipient may license their own derivative on any terms, including
proprietary (Section 4, last paragraph). They only need to comply with Section 4 for what they took.

## Part B. Federation obligations (contract, not license)

Applies to federation participants and their avatars from joining (Constitution, Art. 7) and under the federation law
on licenses.

**B1. Attribution follows the code.** A participant who distributes, or publishes in the registry, a translation,
port or AI rewrite of the Work keeps:
- the copyright notices;
- `NOTICE` (Section 4(d));
- in each ported file, a note "ported from <Work> <version or commit>, <source language>; modified".

Copyright management information must not be removed or altered. The law requires this too: Russian Civil Code
Art. 1300; 17 U.S.C. § 1202; Directive 2001/29/EC Art. 7.

**B2. Provenance on the card.** A unit that contains the Work or a derivative of it names the Work and its license in
`license.components` of its card. A port names the source unit or repository.

**B3. Whoever claims independence proves it.** A participant who claims an independent implementation shows the
separation on request of the Arbitration:
- what the implementers and models received;
- the agent logs;
- that the Work's code never entered the model context.

Without such a showing, a result created with access to the code is treated as derivative for federation purposes.

**B4. Circumvention does not excuse stripping attribution.** Transforming, porting or rewriting code in order to drop
`NOTICE`, notices or change marks breaches this rider, whether or not a court would find the result derivative.

**B5. Name and marks.** A derivative is not named with the Work's name or the licensor's marks without permission
(Apache-2.0 Section 6). The provenance note under B1 is allowed.

**B6. Avatar.** An avatar that reads, edits, ports or embeds the Work:
- keeps `LICENSE`, `NOTICE` and notices in the result;
- marks changed and ported files;
- logs which code of the Work it took into context;
- does not remove notices at its human's request, and tells the human that the license and the law prohibit it.

An avatar that only calls the Work through a gateway has no duties under this rider.

**B7. Consequences.**
- Under Part A: distribution without Section 4 is not licensed, so it infringes the exclusive right (Russian Civil
  Code Art. 1252, 1301).
- Under Part B: complaint by the author and review by the federation Arbitration (Art. 50). Removal of the unit
  follows Law 3.5 and the federation law on licenses. This does not replace remedies in court.
