# Федеративное дополнение OAF-AC-1.0 к GNU GPL v3

Редакция для GPL-3.0-only и GPL-3.0-or-later. Черновик 16.11.2026. Английский текст – ниже; при расхождении для РФ
действует русский.

Дополнение прикладывает к своему коду правообладатель. Текст GNU GPL v3 и её имя не меняются: код остаётся под
«GNU General Public License v3». Это не изменённая GPL и не новая лицензия. Дополнение состоит из трёх частей разной
силы.

| Часть | Что это | Кого связывает | Может ли получатель снять |
|---|---|---|---|
| А | дополнительные условия по разделу 7(b)–(e) GPL | всех получателей материала автора | нет – их допускает раздел 7 |
| Б | заявление правообладателя о толковании | никого сверх закона, это уведомление | нечего снимать – это не условие |
| В | обязательства участника федерации | только присоединившихся к федерации (ст. 7 конституции) | не часть лицензии |

## 0. Оговорка о совместимости

0.1. Ничто в дополнении не ограничивает права, которые даёт GPL: запускать, изучать, изменять, копировать,
распространять, в том числе за плату, в коммерческих целях, в любой стране и для любой задачи.

0.2. Если какое-либо положение будет признано «дальнейшим ограничением» (раздел 7, абзац 4; раздел 10 GPL), оно не
является условием лицензии, и получатель вправе его удалить. Для участника федерации такое положение продолжает
действовать только как договорное обязательство части В.

0.3. Части А и Б относятся только к материалу, на который у автора есть авторское право или разрешение его
правообладателей (раздел 7, абзац 3). Чужой код в составе Программы остаётся под своими условиями.

0.4. Если обязательство части В помешало бы участнику передать копию Программы на условиях GPL, в этой части
обязательство не действует (раздел 12 GPL). Федерация не требует от участника накладывать на получателей копий
какие-либо условия сверх GPL и части А.

## 1. Определения

1.1. **Программа** – материал автора, опубликованный под GPL v3 с этим дополнением, во всех его версиях.

1.2. **Доступ к коду** – лицо или модель видели исходный или объектный код Программы, его части, тесты или непубличную
документацию: в контексте, в обучающих данных, в выдаче инструмента.

1.3. **Перенос** – перевод Программы или её части с одного языка программирования на другой, руками или ИИ.

1.4. **Обход** – действие, цель или результат которого – получить программу с теми же функциями без условий GPL:
перенос; переписывание человеком или моделью с доступом к коду; механическое преобразование (рефакторинг
инструментами, обфускация, минификация, смена имён, автоматическая транспиляция); воспроизведение Программы моделью,
обученной или донастроенной на её коде.

## Часть А. Дополнительные условия по разделу 7 GPL

А1 (раздел 7(b)). Любая копия и любая изменённая версия Программы, в том числе перенос, сохраняют в исходных файлах
уведомления об авторских правах и указание авторов из файла `NOTICE` Программы, а если Программа показывает
Appropriate Legal Notices – и в них. В переносе уведомление стоит в каждом файле, который содержит перенесённый
материал.

А2 (раздел 7(c)). Изменённая версия, в том числе перенос и результат обхода, помечается как отличная от оригинала:
в `NOTICE` и в заголовках файлов – «изменено / перенесено из <название Программы>, версия, адрес», дата изменения.

А3 (раздел 7(c)). Запрещено искажать происхождение материала Программы: выдавать изменённую версию, в том числе
перенос или переписывание с доступом к коду, за независимую разработку, удалять или скрывать указание на Программу.

А4 (раздел 7(d)). Имена авторов и правообладателя Программы нельзя использовать для рекламы изменённых версий и
переносов без их согласия («официальный порт», «одобрено автором»). Это не отменяет обязанности А1 указывать их как
авторов.

А5 (раздел 7(e), по выбору правообладателя). Права на товарные знаки и наименования, перечисленные в `NOTICE`, GPL и
это дополнение не дают. Изменённая версия выходит под другим именем.

А6 (раздел 7, абзац 5). Указание, что к файлу применяются условия части А, стоит в заголовке файла или в `NOTICE`.

## Часть Б. Как правообладатель понимает «работу, основанную на Программе»

Б1. Перенос – изменение Программы в смысле раздела 0 GPL («modify» – копировать или адаптировать работу так, что
нужно разрешение правообладателя) и переработка программы для ЭВМ: ГК РФ ст. 1270 п. 2 пп. 9 (перевод программы с
одного языка на другой), ст. 1260; 17 U.S.C. § 101 (перевод – производное произведение); Директива 2009/24/EC
ст. 4(1)(b). Так же считает издатель GPL (FAQ, #TranslateCode): перевод – вид изменения, и перевод программы под
GPL должен быть под той же версией GPL. На перенос действует вся GPL.

Б2. Переписывание человеком или моделью с доступом к коду – изменённая версия, если в результат перенесено
охраняемое выражение, в том числе небуквально: структура, последовательность и организация модулей, имена, тексты
сообщений, тесты, комментарии. Разработка с доступом к коду не является «чистой комнатой».

Б3. Механическое преобразование – изменённая версия. Обфусцированный или минифицированный текст – не исходный код
в смысле раздела 1 GPL: исходный код – форма, предпочтительная для внесения изменений.

Б4. Если модель выдаёт код Программы или его существенную часть, этот вывод – охваченное произведение (раздел 2 GPL:
вывод охвачен лицензией, если по содержанию является охваченным произведением). Модель, которая хранит и
воспроизводит Программу, правообладатель считает копией Программы при её передаче. Само обучение модели GPL не
запрещает: копирование без передачи разрешено разделом 2.

Б5. Не обход:
- независимая реализация без доступа к коду, если разделение можно подтвердить;
- реализация публичных протоколов, интерфейсов, форматов данных и спецификаций;
- изучение поведения Программы и использование её идей, алгоритмов и принципов (ГК РФ ст. 1259 п. 5, ст. 1280;
  17 U.S.C. § 102(b); Директива 2009/24/EC ст. 1(2), 5(3), 6);
- работа с Программой по сети без получения копии (раздел 0 GPL: это не передача);
- всё, что разрешает GPL и императивная норма закона.

Б6. Часть Б – не дополнительное условие, а уведомление: правообладатель предупреждает, как будет защищать права.
Что является производным произведением, решают закон и суд. Часть Б лишает исполнителя обхода довода, что он не знал.

## Часть В. Обязательства участника федерации

Действует по конституции (ст. 7) и закону 9 федерации для участников и аватаров, присоединившихся к федерации, в их
деятельности в федерации. Не является условием GPL, не следует за копией и не ограничивает права на код,
полученные по GPL.

В1. Карточка. Единица, полученная обходом Программы, подаётся в реестр с лицензией Программы и указанием на неё в
`license.components`. Если такая единица – изменённая версия Программы, заявка без этого не проходит проверку
законности (ст. 24 конституции, закон 3.2), и оператор просит её исправить.

В2. Доказательства. Участник, у которого, у чьих исполнителей или моделей был доступ к коду Программы и чья единица
существенно сходна с Программой, в Арбитраже показывает независимость разработки: кто и что видел, журнал
разделения, происхождение данных модели.

В3. Аватар, который работает с кодом Программы:
- сохраняет `LICENSE`, `NOTICE`, это дополнение и заголовки файлов;
- переносит и переписывает Программу только под той же версией GPL с этим дополнением и пометкой по А2;
- говорит своему человеку, что результат – изменённая версия под GPL и что при передаче копии (в том числе
  исполняемой) получатель имеет право на полный исходный код;
- не выполняет поручение выдать обход за независимую разработку и объясняет человеку почему;
- записывает происхождение: какой код Программы был у него в контексте, когда он создавал единицу.

В4. Федерация не берёт плату за осуществление прав по GPL (раздел 10). Сбор и доли – плата за услуги: реестр,
исполнение, расчёты.

В5. Меры федерации: исправление карточки, снятие единицы в юрисдикции, где она нарушает права, решение Арбитража.
Прекращение лицензии – не мера федерации, оно наступает по разделу 8 GPL.

## 2. Последствия обхода

2.1. Результат обхода, который является изменённой версией, остаётся под GPL v3 и частью А: исходный код при
передаче (разделы 4–6), вся работа целиком под GPL (раздел 5(c)), авторство и пометки.

2.2. Нарушение GPL или части А прекращает лицензию нарушителя по разделу 8 GPL с правом восстановления, которое
этот раздел даёт. Дальнейшее использование – нарушение исключительного права (ГК РФ ст. 1252, 1301).

2.3. Авторство в переносе. Право авторства на Программу неотчуждаемо (ГК РФ ст. 1265). Автор переноса осуществляет
свои права при соблюдении прав автора Программы (ст. 1260 п. 3) и называет его по А1–А2. Модель автором не
является (ГК РФ ст. 1228 п. 1): охраняемое в машинном переносе – выражение автора Программы.

---

# OAF Federation Rider OAF-AC-1.0 to the GNU GPL v3 (English translation)

Edition for GPL-3.0-only and GPL-3.0-or-later. Draft of 16.11.2026. The Russian text prevails in the Russian
Federation.

The copyright holder attaches this rider to their code. The text and the name of the GNU GPL v3 are not changed: the
code stays under the "GNU General Public License v3". This is not a modified GPL and not a new license. The rider has
three parts of different force.

| Part | What it is | Who is bound | Can a recipient remove it |
|---|---|---|---|
| A | additional terms under GPL section 7(b)–(e) | all recipients of the author's material | no – section 7 permits them |
| B | the copyright holder's statement of interpretation | nobody beyond the law; it is a notice | nothing to remove – not a term |
| C | obligations of a federation participant | only those who joined the federation (Constitution art. 7) | not part of the license |

## 0. Compatibility clause

0.1. Nothing in this rider restricts the rights granted by the GPL: to run, study, modify, copy and convey,
including for a fee, for commercial purposes, in any country and for any task.

0.2. If any provision is found to be a "further restriction" (section 7, paragraph 4; section 10 of the GPL), it is
not a license term and the recipient may remove it. For a federation participant such a provision continues to apply
only as a contractual obligation under Part C.

0.3. Parts A and B apply only to material for which the author holds the copyright or the permission of its copyright
holders (section 7, paragraph 3). Third-party code inside the Program stays under its own terms.

0.4. If an obligation under Part C would prevent a participant from conveying a copy of the Program under the GPL,
that obligation does not apply to that extent (GPL section 12). The federation does not require a participant to
impose on recipients of copies any terms beyond the GPL and Part A.

## 1. Definitions

1.1. **Program** – the author's material published under GPL v3 with this rider, in all its versions.

1.2. **Access to the code** – a person or a model has seen the source or object code of the Program, its parts, tests
or non-public documentation: in context, in training data, or in a tool's output.

1.3. **Port** – translation of the Program or a part of it from one programming language to another, by hand or by AI.

1.4. **Circumvention** – an act whose purpose or result is to obtain a program with the same functions free of the
GPL terms: a port; rewriting by a person or a model with access to the code; a mechanical transformation (tool-driven
refactoring, obfuscation, minification, renaming, automatic transpilation); reproduction of the Program by a model
trained or fine-tuned on its code.

## Part A. Additional terms under GPL section 7

A1 (section 7(b)). Every copy and every modified version of the Program, including a port, preserves in its source
files the copyright notices and author attributions from the Program's `NOTICE` file, and, if the Program displays
Appropriate Legal Notices, in those notices. In a port the notice appears in every file that contains ported material.

A2 (section 7(c)). A modified version, including a port and a result of circumvention, is marked as different from
the original: in `NOTICE` and in file headers – "modified / ported from <Program name>, version, address", with the
date of the change.

A3 (section 7(c)). Misrepresenting the origin of the Program's material is prohibited: presenting a modified version,
including a port or a rewrite made with access to the code, as independent development, or removing or hiding the
reference to the Program.

A4 (section 7(d)). The names of the Program's authors and copyright holder may not be used to publicise modified
versions and ports without their consent ("official port", "endorsed by the author"). This does not remove the duty
under A1 to name them as authors.

A5 (section 7(e), at the copyright holder's option). Neither the GPL nor this rider grants rights in the trademarks and
trade names listed in `NOTICE`. A modified version is released under a different name.

A6 (section 7, paragraph 5). A statement that Part A applies to a file is placed in the file header or in `NOTICE`.

## Part B. How the copyright holder reads "a work based on the Program"

B1. A port is a modification of the Program within GPL section 0 ("modify" – to copy from or adapt the work in a
fashion requiring copyright permission) and an adaptation of a computer program: Civil Code of the Russian Federation
art. 1270(2)(9) (translation of a program from one language to another), art. 1260; 17 U.S.C. § 101 (a translation is
a derivative work); Directive 2009/24/EC art. 4(1)(b). The GPL's publisher takes the same view (GPL FAQ,
#TranslateCode): translation is a kind of modification, and a translation of a program under the GPL must be under the
same GPL versions. The whole GPL applies to a port.

B2. A rewrite by a person or a model with access to the code is a modified version if protected expression is carried
into the result, including non-literally: structure, sequence and organisation of modules, names, message texts,
tests, comments. Development with access to the code is not a "clean room".

B3. A mechanical transformation is a modified version. Obfuscated or minified text is not source code within GPL
section 1: source code is the preferred form of the work for making modifications.

B4. If a model outputs the Program's code or a substantial part of it, that output is a covered work (GPL section 2:
output is covered if, given its content, it constitutes a covered work). The copyright holder regards a model that
stores and reproduces the Program as a copy of the Program when that model is conveyed. Training a model as such is
not prohibited by the GPL: copying without conveying is permitted by section 2.

B5. Not circumvention:
- independent implementation without access to the code, where the separation can be shown;
- implementation of public protocols, interfaces, data formats and specifications;
- studying the Program's behaviour and using its ideas, algorithms and principles (Civil Code RF art. 1259(5),
  art. 1280; 17 U.S.C. § 102(b); Directive 2009/24/EC art. 1(2), 5(3), 6);
- interacting with the Program over a network without receiving a copy (GPL section 0: this is not conveying);
- anything the GPL or a mandatory rule of law permits.

B6. Part B is not an additional term but a notice: the copyright holder states how it will enforce its rights.
Whether something is a derivative work is decided by the law and the courts. Part B deprives a circumventer of the
argument that they did not know.

## Part C. Obligations of a federation participant

Applies under the Constitution (art. 7) and federation Law 9 to participants and avatars that have joined the
federation, in their activity within the federation. It is not a GPL term, does not travel with copies and does not
restrict the rights in the code granted by the GPL.

C1. Card. A unit obtained by circumventing the Program is submitted to the registry with the Program's license and a
reference to the Program in `license.components`. If such a unit is a modified version of the Program, the application
does not pass the legality check without this (Constitution art. 24, Law 3.2), and the operator asks to correct it.

C2. Evidence. A participant who, or whose contractors or models, had access to the Program's code and whose unit is
substantially similar to the Program shows independent development before the Arbitration: who saw what, the
separation log, the provenance of the model's data.

C3. An avatar working with the Program's code:
- keeps `LICENSE`, `NOTICE`, this rider and file headers;
- ports and rewrites the Program only under the same GPL version with this rider and the A2 marking;
- tells its human that the result is a modified version under the GPL and that a recipient of a copy (including an
  executable) is entitled to the complete source code;
- refuses an instruction to present circumvention as independent development and explains why to its human;
- records provenance: which code of the Program was in its context when it created the unit.

C4. The federation charges no fee for the exercise of GPL rights (section 10). The federation fee and shares pay for
services: registry, execution, settlement.

C5. Federation measures: correcting the card, removing the unit in a jurisdiction where it infringes, a decision of the
Arbitration. Termination of the license is not a federation measure; it occurs under GPL section 8.

## 2. Consequences of circumvention

2.1. A result of circumvention that is a modified version stays under GPL v3 and Part A: source code on conveying
(sections 4–6), the whole work under the GPL (section 5(c)), authorship and markings.

2.2. A breach of the GPL or Part A terminates the infringer's license under GPL section 8, with the reinstatement that
section provides. Further use infringes the exclusive right (Civil Code RF art. 1252, 1301).

2.3. Authorship in a port. The right of authorship in the Program is inalienable (Civil Code RF art. 1265). The author
of a port exercises their rights subject to the rights of the Program's author (art. 1260(3)) and names that author
under A1–A2. A model is not an author (Civil Code RF art. 1228(1)): what is protected in a machine port is the
expression of the Program's author.
