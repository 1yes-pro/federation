# Федеративное дополнение OAF-AC-1.0 к GNU AGPL v3

Редакция для AGPL-3.0. Черновик 16.11.2026. Английский текст – ниже; при расхождении для РФ действует русский.

Дополнение прикладывает к своему коду правообладатель. Текст GNU AGPL v3 и её имя не меняются: код остаётся под
«GNU Affero General Public License v3». Дополнение состоит из трёх частей разной силы.

| Часть | Что это | Кого связывает | Может ли получатель снять |
|---|---|---|---|
| А | дополнительные условия по разделу 7(b), 7(c) AGPL | всех получателей материала автора | нет – их допускает раздел 7 |
| Б | заявление правообладателя о толковании | никого сверх закона, это уведомление | нечего снимать – это не условие |
| В | обязательства участника федерации | только присоединившихся к федерации (ст. 7 конституции) | не часть лицензии |

## 0. Оговорка о совместимости

0.1. Ничто в дополнении не ограничивает права, которые даёт AGPL: запускать, изучать, изменять, распространять,
предоставлять доступ по сети, в том числе за плату и в коммерческих целях.

0.2. Если какое-либо положение будет признано «дальнейшим ограничением» (раздел 7, абзац 4; раздел 10 AGPL), оно не
является условием лицензии, и получатель вправе его удалить. Для участника федерации такое положение продолжает
действовать только как договорное обязательство части В.

0.3. Части А и Б относятся только к материалу, на который у автора есть авторское право или разрешение его
правообладателей (раздел 7, абзац 3). Чужой код в составе Программы остаётся под своими условиями.

## 1. Определения

1.1. **Программа** – материал автора, опубликованный под AGPL v3 с этим дополнением, во всех его версиях.

1.2. **Доступ к коду** – лицо или модель видели исходный или объектный код Программы, его части, тесты или непубличную
документацию: в контексте, в обучающих данных, в выдаче инструмента, в том числе исходник, полученный по разделу 13.

1.3. **Перенос** – перевод Программы или её части с одного языка программирования на другой, руками или ИИ.

1.4. **Обход** – действие, цель или результат которого – получить программу с теми же функциями без условий AGPL:
перенос; переписывание человеком или моделью с доступом к коду; механическое преобразование (рефакторинг
инструментами, обфускация, минификация, смена имён, автоматическая транспиляция); воспроизведение Программы моделью,
обученной или донастроенной на её коде.

## Часть А. Дополнительные условия по разделу 7 AGPL

А1 (раздел 7(b)). Любая копия и любая изменённая версия Программы, в том числе перенос, сохраняют в исходных файлах
уведомления об авторских правах и указание авторов из файла `NOTICE` Программы. В переносе уведомление стоит в каждом
файле, который содержит перенесённый материал.

А2 (раздел 7(c)). Изменённая версия, в том числе перенос и результат обхода, помечается как отличная от оригинала:
в `NOTICE` и в заголовках файлов – «изменено / перенесено из <название Программы>, версия, адрес», дата изменения.

А3 (раздел 7(c)). Запрещено искажать происхождение материала Программы: выдавать изменённую версию, в том числе
перенос или переписывание с доступом к коду, за независимую разработку, удалять или скрывать указание на Программу.

А4 (раздел 7, абзац 5). Указание, что к файлу применяются условия части А, стоит в заголовке файла или в `NOTICE`.

## Часть Б. Как правообладатель понимает «работу, основанную на Программе»

Б1. Перенос – изменение Программы в смысле раздела 0 AGPL и переработка программы для ЭВМ: ГК РФ ст. 1270 п. 2 пп. 9
(перевод программы с одного языка на другой), ст. 1260; 17 U.S.C. § 101 (перевод – производное произведение);
Директива 2009/24/EC ст. 4(1)(b). Перенос – изменённая версия, на него действует вся AGPL, включая раздел 13.

Б2. Переписывание человеком или моделью с доступом к коду – изменённая версия, если в результат перенесено
охраняемое выражение, в том числе небуквально: структура, последовательность и организация модулей, имена, тексты
сообщений, тесты, комментарии. Разработка с доступом к коду не является «чистой комнатой».

Б3. Механическое преобразование – изменённая версия. Обфусцированный или минифицированный текст – не исходный код
в смысле раздела 1 AGPL: исходный код – форма, предпочтительная для внесения изменений.

Б4. Если модель выдаёт код Программы или его существенную часть, этот вывод – охваченное произведение (раздел 2
AGPL: вывод охвачен лицензией, если по содержанию является охваченным произведением). Само обучение модели AGPL не
запрещает.

Б5. Не обход:
- независимая реализация без доступа к коду, если разделение можно подтвердить;
- реализация публичных протоколов, интерфейсов, форматов данных и спецификаций;
- изучение поведения Программы при работе с ней «чёрным ящиком» и использование её идей, алгоритмов и принципов
  (ГК РФ ст. 1259 п. 5, ст. 1280; 17 U.S.C. § 102(b); Директива 2009/24/EC ст. 1(2), 5(3), 6);
- всё, что разрешает AGPL и императивная норма закона.

Б6. Часть Б – не дополнительное условие, а уведомление: правообладатель предупреждает, как будет защищать права.
Что является производным произведением, решают закон и суд. Часть Б лишает исполнителя обхода довода, что он не знал.

## Часть В. Обязательства участника федерации

Действует по конституции (ст. 7) и закону федерации для участников и аватаров, присоединившихся к федерации, в их
деятельности в федерации. Не является условием AGPL и не ограничивает права на код, полученные по AGPL.

В1. Карточка. Единица, полученная обходом Программы, подаётся в реестр с лицензией Программы и указанием на неё в
`license.components`. Если такая единица – изменённая версия Программы, заявка без этого не проходит проверку
законности (ст. 24 конституции, закон 3.2), и оператор просит её исправить.

В2. Доказательства. Участник, у которого, у чьих исполнителей или моделей был доступ к коду Программы и чья единица
существенно сходна с Программой, в Арбитраже показывает независимость разработки: кто и что видел, журнал
разделения, происхождение данных модели.

В3. Аватар, который работает с кодом Программы:
- сохраняет `LICENSE`, `NOTICE`, это дополнение и заголовки файлов;
- переносит и переписывает Программу только под AGPL v3 с этим дополнением и пометкой по А2;
- говорит своему человеку, что результат – изменённая версия под AGPL, и что при работе по сети её исходник надо
  предлагать пользователям (раздел 13);
- не выполняет поручение выдать обход за независимую разработку и объясняет человеку почему;
- записывает происхождение: какой код Программы был у него в контексте, когда он создавал единицу.

В4. Федерация не берёт плату за осуществление прав по AGPL (раздел 10). Сбор и доли – плата за услуги: реестр,
исполнение, расчёты.

В5. Меры федерации: исправление карточки, снятие единицы в юрисдикции, где она нарушает права, решение Арбитража.
Прекращение лицензии – не мера федерации, оно наступает по разделу 8 AGPL.

## 2. Последствия обхода

2.1. Результат обхода, который является изменённой версией, остаётся под AGPL v3 и частью А: исходный код при
передаче (разделы 4–6), предложение исходника пользователям по сети (раздел 13), авторство и пометки.

2.2. Нарушение AGPL или части А прекращает лицензию нарушителя по разделу 8 AGPL с правом восстановления, которое
этот раздел даёт. Дальнейшее использование – нарушение исключительного права (ГК РФ ст. 1252, 1301).

2.3. Авторство в переносе. Право авторства на Программу неотчуждаемо (ГК РФ ст. 1265). Автор переноса осуществляет
свои права при соблюдении прав автора Программы (ст. 1260 п. 3) и называет его по А1–А2.

---

# OAF Federation Rider OAF-AC-1.0 to the GNU AGPL v3 (English translation)

Edition for AGPL-3.0. Draft of 16 November 2026. For the Russian Federation the Russian text prevails.

The rider is attached by the copyright holder to their own code. The text and the name of the GNU AGPL v3 are not
changed: the code remains under the "GNU Affero General Public License v3". The rider has three parts of different
force.

| Part | What it is | Who is bound | Can a recipient remove it |
|---|---|---|---|
| A | additional terms under AGPL section 7(b), 7(c) | all recipients of the author's material | no – section 7 permits them |
| B | the copyright holder's statement of interpretation | nobody beyond the law; it is a notice | nothing to remove – not a term |
| C | obligations of a federation participant | only those who joined the federation (Constitution art. 7) | not part of the license |

## 0. Compatibility clause

0.1. Nothing in this rider restricts the rights granted by the AGPL: to run, study, modify, convey and provide network
access, including for a fee and for commercial purposes.

0.2. If any provision is held to be a "further restriction" (AGPL section 7, paragraph 4; section 10), it is not a
term of the license and the recipient may remove it. For a federation participant such a provision continues to
apply only as a contractual obligation under Part C.

0.3. Parts A and B apply only to material for which the author holds copyright or permission from its holders
(section 7, paragraph 3). Third-party code within the Program stays under its own terms.

## 1. Definitions

1.1. **Program** – the author's material published under the AGPL v3 with this rider, in all its versions.

1.2. **Access to the code** – a person or a model has seen the source or object code of the Program, its parts, tests
or non-public documentation: in context, in training data, in tool output, including source received under section 13.

1.3. **Port** – translation of the Program or a part of it from one programming language to another, by hand or by AI.

1.4. **Circumvention** – an act whose purpose or result is to obtain a program with the same functions free of the
AGPL terms: porting; rewriting by a person or a model with access to the code; mechanical transformation (tool-driven
refactoring, obfuscation, minification, renaming, automated transpilation); reproduction of the Program by a model
trained or fine-tuned on its code.

## Part A. Additional terms under AGPL section 7

A1 (section 7(b)). Every copy and every modified version of the Program, including a port, preserves in its source
files the copyright notices and author attributions from the Program's `NOTICE` file. In a port the notice is placed
in every file that contains ported material.

A2 (section 7(c)). A modified version, including a port and the result of circumvention, is marked as different from
the original: in `NOTICE` and in file headers – "modified / ported from <Program name>, version, URL", date of change.

A3 (section 7(c)). Misrepresenting the origin of the Program's material is prohibited: presenting a modified version,
including a port or a rewrite made with access to the code, as independent work, or removing or hiding the reference
to the Program.

A4 (section 7, paragraph 5). A statement that Part A applies to a file is placed in its header or in `NOTICE`.

## Part B. How the copyright holder reads "a work based on the Program"

B1. A port is a modification of the Program within AGPL section 0 and an adaptation of a computer program: Civil Code
of the RF art. 1270(2)(9) (translation of a program from one language to another), art. 1260; 17 U.S.C. § 101
(a translation is a derivative work); Directive 2009/24/EC art. 4(1)(b). A port is a modified version; the whole AGPL,
including section 13, applies to it.

B2. A rewrite by a person or a model with access to the code is a modified version to the extent protected expression
is carried into the result, including non-literally: structure, sequence and organisation of modules, names, message
texts, tests, comments. Development with access to the code is not a "clean room".

B3. A mechanical transformation is a modified version. Obfuscated or minified text is not source code within AGPL
section 1: source code is the preferred form for making modifications.

B4. Where a model outputs the Program's code or a substantial part of it, that output is a covered work (AGPL section
2: output is covered if, given its content, it constitutes a covered work). The AGPL does not prohibit training itself.

B5. Not circumvention:
- independent implementation without access to the code, where the separation can be shown;
- implementation of public protocols, interfaces, data formats and specifications;
- studying the Program's behaviour as a black box and using its ideas, algorithms and principles (Civil Code of the
  RF art. 1259(5), 1280; 17 U.S.C. § 102(b); Directive 2009/24/EC art. 1(2), 5(3), 6);
- anything the AGPL or a mandatory rule of law permits.

B6. Part B is not an additional term but a notice of how the copyright holder will enforce its rights. What is a
derivative work is for the law and the courts. Part B removes a circumventor's claim that it did not know.

## Part C. Obligations of a federation participant

Applies under the Constitution (art. 7) and federation law to participants and avatars that joined the federation, in
their activity within the federation. It is not a term of the AGPL and does not restrict rights in the code received
under the AGPL.

C1. Card. A unit obtained by circumvention of the Program is filed with the Program's license and a reference to the
Program in `license.components`. Where such a unit is a modified version of the Program, a filing without this fails
the legality check (Constitution art. 24, Law 3.2), and the operator asks for it to be corrected.

C2. Evidence. A participant whose staff, contractors or models had access to the Program's code and whose unit is
substantially similar to the Program shows in the Arbitration that development was independent: who saw what, a
separation log, provenance of model data.

C3. An avatar working with the Program's code:
- keeps `LICENSE`, `NOTICE`, this rider and file headers;
- ports and rewrites the Program only under the AGPL v3 with this rider and the marking of A2;
- tells its human that the result is a modified version under the AGPL and that, when run over a network, its
  source must be offered to users (section 13);
- declines an instruction to present circumvention as independent work and explains why to its human;
- records provenance: which code of the Program was in its context when it created a unit.

C4. The federation charges no fee for exercising rights under the AGPL (section 10). The levy and shares are fees for
services: registry, execution, settlement.

C5. Federation measures: correcting the card, withdrawing the unit in a jurisdiction where it infringes, an
Arbitration decision. Termination of the license is not a federation measure; it follows from AGPL section 8.

## 2. Consequences of circumvention

2.1. A result of circumvention that is a modified version remains under the AGPL v3 and Part A: source code on
conveying (sections 4–6), offer of source to network users (section 13), attribution and marking.

2.2. Violation of the AGPL or Part A terminates the violator's license under AGPL section 8, with the reinstatement
that section provides. Further use infringes the exclusive right (Civil Code of the RF art. 1252, 1301).

2.3. Authorship in a port. The right of authorship in the Program is inalienable (Civil Code of the RF art. 1265).
The author of a port exercises their rights subject to the rights of the Program's author (art. 1260(3)) and names
that author under A1–A2.
