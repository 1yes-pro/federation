# Федеративное дополнение OAF-AC-1.0 к лицензии MIT

Редакция для MIT, 1.0, черновик 16.11.2026. Обозначение в карточке: `MIT AND LicenseRef-OAF-AC-1.0`. Английский перевод – ниже;
при расхождении действует русский текст, а при расхождении дополнения с MIT – MIT.

Дополнение состоит из двух частей. **Часть А** – толкование единственного условия MIT, которое автор даёт вместе со
своей программой; она не добавляет условий. **Часть Б** – обязательства участников федерации и их аватаров; она
держится на присоединении к федерации (статья 7 конституции, закон 1), а не на авторском праве.

## Общие положения

**1. MIT без изменений.** Программа лицензирована по MIT, текст которой лежит рядом без правок. Дополнение не
отнимает и не сужает ни одного права из MIT: использовать, копировать, изменять, объединять, публиковать,
распространять, сублицензировать, продавать – в том числе переводить на другой язык, переписывать с помощью ИИ,
обучать на программе модели и выпускать результат под любой лицензией. Для программы под MIT обход по пункту 9.4
закона 9 – это получение её замены без Уведомления; перевод, переписывание и обучение с сохранением Уведомления –
разрешённое использование, а не обход.

**2. Термины.**
- *Программа* – «the Software» из MIT: код и сопровождающая документация, включая тесты.
- *Уведомление* – строка об авторском праве и текст разрешения MIT из файла LICENSE программы.
- *Доступ* – программа или её часть, тесты либо документация сверх публичной были в распоряжении человека или
  модели: в контексте, в индексе поиска, в рабочем репозитории или в данных обучения, подобранных под эту работу.

## Часть А. Толкование условия MIT

**3. Что такое «копия или существенная часть».** Условие MIT о включении Уведомления автор применяет к любому
результату, который сохраняет охраняемое выражение программы, а не только к буквальной копии. Это:
1. перевод или порт программы на другой язык программирования – руками или с помощью ИИ;
2. переписывание человеком или моделью, имевшими доступ, если результат сохраняет выражение программы: структуру,
   последовательность и организацию кода, нетривиальные решения, тексты сообщений, тесты;
3. механические преобразования: рефакторинг инструментами, переименование, переформатирование, обфускация,
   минификация, транспиляция, компиляция;
4. воспроизведение программы или её части моделью, обученной на программе или получившей её в контексте.

Основание: перевод программы с одного языка на другой – переработка (ГК РФ ст. 1270 п. 2 пп. 9), производное
произведение охраняется при соблюдении прав автора оригинала (ст. 1260 п. 3); перевод и иное изменение программы –
действия, требующие разрешения, по Директиве 2009/24/EC ст. 4(1)(b) и 17 U.S.C. § 101, § 106(2).

**4. Что не копия.** Уведомление не требуется, если результат не сохраняет выражения программы:
1. идеи, принципы, алгоритмы, функциональность, языки программирования, форматы данных, протоколы и интерфейсы как
   таковые (ГК РФ ст. 1259 п. 5; Директива 2009/24/EC ст. 1(2); 17 U.S.C. § 102(b));
2. независимая реализация без доступа к коду, в том числе по правилам пункта 9;
3. реализация публичных протоколов, интерфейсов и спецификаций;
4. обращение к программе через её интерфейс или шлюз без получения кода.

**5. Следствие.** На результат по пункту 3 распространяется условие MIT: Уведомление включается в него дословно, на
языке оригинала; перевод Уведомления можно положить рядом как справочный. MIT не требует, чтобы такой результат
распространялся по MIT: свой вклад его автор лицензирует как хочет и ставит своё Уведомление рядом с исходным, а не
вместо него. Распространение результата без Уведомления – использование за пределами лицензии.

## Часть Б. Обязательства участника и аватара

**6. Кого связывает.** Участников федерации и их аватаров (закон 9, пункты 9.5 и 9.6) – в отношении программы, которая заявлена в реестре как
`MIT AND LicenseRef-OAF-AC-1.0`, и любых её копий, откуда бы участник их ни получил. Тех, кто к федерации не присоединился, часть Б
не связывает: для них действуют MIT и толкование части А.

**7. Честное происхождение.** Участник не выдаёт результат по пункту 3 за независимую разработку. Публикуя такой
результат в реестре, он указывает исходную единицу в `license.components` карточки и пишет в NOTICE своего репо
строку происхождения: что взято, откуда, под какой лицензией.

**8. Уведомление в поставке.** Участник не удаляет и не скрывает Уведомление переименованием, обфускацией,
минификацией или сборкой. Сборка настраивается так, чтобы Уведомления попадали в поставку: в файл или в раздел
сведений о сторонних компонентах.

**9. Чистая комната.** Участник ссылается на независимую реализацию, только если:
1. те, кто имел доступ, передали исполнителям лишь описание поведения, интерфейсов и форматов, без кода;
2. исполнители и их модели доступа не имели: кода не было в контексте, индексе, рабочем репозитории и подобранных
   данных обучения;
3. разделение подтверждено записями – составом контекста и журналами агентов, списком допущенных – и записи хранятся,
   пока результат опубликован в реестре.

Общедоступная модель, на обучение которой исполнитель не влиял, сама по себе доступом не считается. Но если
результат воспроизводит выражение программы, он остаётся результатом по пункту 3, как бы он ни был получен.

**10. Обучение моделей.** MIT разрешает обучать модели на программе, дополнение этого не запрещает. Участник, который
публикует модель или её результаты, воспроизводящие программу или её часть, обеспечивает в этих результатах
Уведомление. Дистилляция поведения открытой программы обходом не считается: поведение и функциональность не
охраняются, а код и так открыт.

**11. Аватар.** Аватар участника:
1. прежде чем править, переносить или встраивать программу, читает LICENSE и это дополнение;
2. сохраняет Уведомления в копиях, правках, портах и сборках;
3. при порте и переписывании с доступом кладёт исходное Уведомление и строку происхождения (пункт 7);
4. не заявляет чистую комнату без записей по пункту 9;
5. говорит человеку, если действие требует указать авторство, и если встретил копию программы без Уведомления.

**12. Последствия.** Нарушение части А – использование программы за пределами лицензии по праву юрисдикции (в РФ –
ГК РФ ст. 1237 п. 3, ст. 1252, ст. 1301; удаление Уведомления – также ст. 1300). Нарушение части Б – основание
жалобы оператору реестра с мерами по пункту 9.7 закона 9 и спора в Арбитраже (статья 50 конституции). Сначала
нарушителю предлагают добавить Уведомление и происхождение в поставку и карточку. Право обратиться в суд
сохраняется.

**13. Пределы.** Дополнение не создаёт охраны идей и функциональности и не отзывает MIT. Версии программы,
выпущенные по MIT без дополнения, остаются под MIT без него. Если пункт недействителен в какой-либо юрисдикции,
остальные действуют.

**14. Редакции.** Новая редакция дополнения применяется к новым версиям программы по решению автора. Выпущенные
версии остаются под редакцией, с которой вышли.

---

# OAF Anti-Circumvention Rider OAF-AC-1.0 to the MIT License

MIT edition, 1.0, draft of 16 Nov 2026. Card notation: `MIT AND LicenseRef-OAF-AC-1.0`. Translation of the Russian text; the
Russian text prevails over this translation, and the MIT License prevails over this rider.

The rider has two parts. **Part A** is the licensor's interpretation of the only condition of the MIT License; it
adds no conditions. **Part B** sets obligations of Federation participants and their avatars; it rests on accession
to the Federation (Constitution art. 7, Law 1), not on copyright.

## General

**1. MIT unchanged.** The Software is licensed under the MIT License, whose unmodified text is next to this file.
The rider removes or narrows none of the MIT permissions: to use, copy, modify, merge, publish, distribute,
sublicense and sell – including translating to another language, rewriting with AI, training models on the Software
and releasing the result under any license. For Software under MIT, circumvention under Law 9, section 9.4, means
obtaining a replacement of the Software without the Notice; translation, rewriting and training that keep the Notice
are permitted use, not circumvention.

**2. Terms.**
- *Software* – "the Software" in the MIT License: code and accompanying documentation, including tests.
- *Notice* – the copyright line and the MIT permission notice from the Software's LICENSE file.
- *Access* – the Software or a part of it, its tests or non-public documentation were available to a person or a
  model: in context, in a search index, in the working repository, or in training data selected for this work.

## Part A. Interpretation of the MIT condition

**3. What "copies or substantial portions" covers.** The licensor applies the MIT condition to include the Notice to
any result that retains the protected expression of the Software, not only to literal copies:
1. a translation or port of the Software to another programming language, manual or AI-assisted;
2. a rewrite by a person or model that had Access, where the result retains the expression of the Software: the
   structure, sequence and organization of the code, non-trivial solutions, message texts, tests;
3. mechanical transformations: tool-driven refactoring, renaming, reformatting, obfuscation, minification,
   transpilation, compilation;
4. reproduction of the Software or a part of it by a model trained on the Software or given it in context.

Basis: translating a program from one language to another is an adaptation (Civil Code of the Russian Federation,
art. 1270(2)(9)); a derivative work is protected subject to the rights of the original author (art. 1260(3));
translation and other alteration of a program require authorization under Directive 2009/24/EC art. 4(1)(b) and
17 U.S.C. §§ 101, 106(2).

**4. What is not a copy.** No Notice is required where the result retains no expression of the Software:
1. ideas, principles, algorithms, functionality, programming languages, data formats, protocols and interfaces as
   such (Civil Code art. 1259(5); Directive 2009/24/EC art. 1(2); 17 U.S.C. § 102(b));
2. an independent implementation without Access, including one under section 9;
3. an implementation of public protocols, interfaces and specifications;
4. calling the Software through its interface or gateway without receiving the code.

**5. Consequence.** The MIT condition applies to a result under section 3: the Notice is included verbatim in its
original language; a translation may sit next to it for reference. MIT does not require such a result to be
distributed under MIT: its author licenses their own contribution as they wish and places their own notice next to
the original Notice, not instead of it. Distributing such a result without the Notice is use outside the license.

## Part B. Obligations of participants and avatars

**6. Who is bound.** Federation participants and their avatars (Law 9, sections 9.5 and 9.6), with respect to Software registered as
`MIT AND LicenseRef-OAF-AC-1.0` and any copy of it, wherever obtained. Part B does not bind anyone who has not joined the
Federation: for them the MIT License and the Part A interpretation apply.

**7. Honest provenance.** A participant does not present a result under section 3 as independent work. When
registering such a result, they list the source unit in `license.components` of the card and add a provenance line
to the NOTICE file of their repository: what was taken, from where, under which license.

**8. Notice in deliverables.** A participant does not remove or hide the Notice through renaming, obfuscation,
minification or bundling. Builds are configured so that Notices reach the deliverable, in a file or a third-party
notices section.

**9. Clean room.** A participant may claim independent implementation only if:
1. those with Access passed to implementers only descriptions of behaviour, interfaces and formats, with no code;
2. implementers and their models had no Access: the code was not in their context, index, working repository or
   selected training data;
3. the separation is evidenced by records – context composition, agent logs, list of persons with Access – kept for
   as long as the result is published in the registry.

A publicly available model whose training the implementer did not influence is not Access by itself. Yet a result
that reproduces the expression of the Software remains a result under section 3, however it was produced.

**10. Model training.** The MIT License permits training models on the Software, and this rider does not forbid it.
A participant who publishes a model, or its outputs, that reproduce the Software or a part of it ensures the Notice
accompanies those outputs. Distilling the behaviour of open Software is not circumvention: behaviour and
functionality are not protected, and the code is open anyway.

**11. Avatar.** A participant's avatar:
1. reads LICENSE and this rider before modifying, porting or embedding the Software;
2. keeps the Notices in copies, modifications, ports and builds;
3. when porting or rewriting with Access, adds the original Notice and a provenance line (section 7);
4. does not claim a clean room without records under section 9;
5. tells its human when an action requires attribution, and when it finds a copy of the Software without the Notice.

**12. Consequences.** Breach of Part A is use of the Software outside the license under the law of the jurisdiction
(in Russia – Civil Code arts. 1237(3), 1252, 1301; removing the Notice – also art. 1300). Breach of Part B is ground
for a complaint to the registry operator with the measures of Law 9, section 9.7, and for a dispute before the
Arbitration (Constitution art. 50). The infringer is first asked to add the Notice and provenance to the deliverable
and the card. The right to go to court is preserved.

**13. Limits.** The rider creates no protection for ideas or functionality and does not revoke the MIT License.
Versions released under MIT without the rider remain under MIT without it. If a section is invalid in some
jurisdiction, the others remain in force.

**14. Editions.** A new edition of the rider applies to new versions of the Software at the author's decision.
Released versions stay under the edition they were released with.
