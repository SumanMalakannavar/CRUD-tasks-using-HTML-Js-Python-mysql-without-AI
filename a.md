# Naming Conventions and Coding Standards

Naming conventions and coding standards make code easier to read, review, maintain, and extend. They are shared guidelines for how a team names program elements and formats and organizes code.

## 1. Naming conventions

A naming convention is a consistent pattern for naming variables, functions, classes, files, and other elements. Common styles include:

| Style | Example | Common use |
| --- | --- | --- |
| `camelCase` | `firstName`, `getUserById` | JavaScript, React, Node.js, and Java variables and methods |
| `PascalCase` | `UserProfile`, `UserService` | Classes in Java and Python; React components |
| `snake_case` | `first_name`, `get_user_by_id` | Python variables and functions |
| `UPPER_SNAKE_CASE` | `MAX_RETRIES`, `DATABASE_URL` | Constants in Python and Java; often constants in JavaScript |
| `kebab-case` | `user-profile.css` | Many web filenames and CSS class names |

These are conventions, not universal language requirements. Follow the established style of the project and its framework.

### What is camel case?

In **camelCase**, the first word starts with a lowercase letter and each following word starts with an uppercase letter, with no spaces or separators: `userEmailAddress`. In **PascalCase** (also called UpperCamelCase), the first word also starts with an uppercase letter: `UserEmailAddress`.

Examples:

```js
const userName = "Asha";
function getUserName() {}

function UserCard() { // A React component uses PascalCase
  return <p>{userName}</p>;
}
```

JavaScript, React, Node.js, and Java commonly use camelCase for variables and functions or methods. They commonly use PascalCase for classes; React component names must start with an uppercase letter so JSX treats them as components. Python generally uses `snake_case` for variables and functions and `PascalCase` for classes instead.

## 2. Suggested conventions by technology

| Technology | Typical naming and style guidance |
| --- | --- |
| JavaScript | Use `camelCase` for variables and functions, `PascalCase` for classes, and a consistent project convention for constants. Use semicolons and quotes consistently according to the project's formatter and lint rules. |
| React | Use `PascalCase` for component names and component files when the project follows that convention; use `camelCase` for props, functions, and hooks. Custom hooks should start with `use`, such as `useUserData`. Keep components focused and use semantic HTML. |
| Node.js | Use JavaScript conventions. Use clear module names, handle asynchronous operations and errors explicitly, and keep configuration and secrets out of source code. |
| Python | Follow PEP 8: `snake_case` for functions, variables, and modules; `PascalCase` for classes; and `UPPER_SNAKE_CASE` for constants. Use four spaces for indentation and format consistently. |
| Java | Use `camelCase` for variables and methods, `PascalCase` for classes and interfaces, lowercase package names, and `UPPER_SNAKE_CASE` for constants. Keep each public class in a suitably named source file. |

Tools such as ESLint and Prettier are commonly used in JavaScript projects, while Python projects often use Ruff and Black. Java projects may use a formatter, Checkstyle, or another agreed style tool. Use the tools and configuration already adopted by the repository.

## 3. Dynamically typed, statically typed, and scripting languages

These terms describe different things and should not be treated as synonyms:

- **Dynamically typed** means types are associated with values at runtime rather than being required in every variable declaration and checked by the compiler before the program runs. JavaScript and Python are dynamically typed. Both can still use optional type annotations or analysis tools.
- **Statically typed** means types are checked before execution, commonly during compilation. Java is statically typed.
- **Strongly typed** and **weakly typed** describe how readily a language permits or performs conversions between different types. The terms have no single precise definition in all contexts. JavaScript performs some implicit conversions, so it is often described as weakly typed in introductory material. Python is usually described as dynamically and strongly typed: it does not generally combine unrelated types implicitly, such as adding a string to an integer.
- A **scripting language** is a broad label for a language often used to automate tasks or run through an interpreter or runtime. JavaScript and Python are commonly used this way. “Scripting” does not determine whether a language is dynamically or statically typed. JavaScript, for example, is both commonly used as a scripting language and dynamically typed.

JavaScript runs in browsers and also in Node.js. Node.js is a runtime for JavaScript, not a separate programming language. React is a JavaScript library for building user interfaces, not a language. TypeScript, often used with React or Node.js, adds static type checking to JavaScript and is compiled to JavaScript.

## 4. Case-sensitive and case-insensitive names

A case-sensitive language treats uppercase and lowercase letters as different characters in identifiers. JavaScript, Python, and Java are case-sensitive:

```js
const userName = "Asha";
const username = "Ravi";
// These are two different JavaScript identifiers.
```

In Python, `total` and `Total` are also different names. Be consistent with capitalization to avoid confusing mistakes.

Case sensitivity can vary by context. For example, HTML tag and attribute names are generally case-insensitive in HTML documents, while JavaScript identifiers remain case-sensitive. Some filesystems distinguish filename case and others do not. Do not assume that every technology or environment handles case the same way.

## 5. Why good names and coding standards matter

- **Readability:** `calculateMonthlyTotal` communicates intent better than `cmt`.
- **Maintainability:** consistent code is easier to modify and debug.
- **Collaboration:** teammates can understand and review each other's work faster.
- **Fewer mistakes:** consistent capitalization and clear names reduce accidental mismatches.
- **Tool support:** formatters and linters can detect style problems and some common errors.
- **Growth:** standards help a codebase stay coherent as more files and contributors are added.

## 6. Practical guidelines

1. Choose meaningful names that describe purpose, not just type or position.
2. Use the language and framework conventions shown in the project; do not mix styles without a reason.
3. Use verbs for actions (`saveUser`, `readFile`) and nouns for data or objects (`user`, `fileContents`).
4. Use clear boolean names such as `isActive`, `hasPermission`, or `canSubmit`.
5. Avoid unclear abbreviations, unnecessary prefixes, and names that differ only by capitalization.
6. Keep functions focused, format code consistently, and use a formatter or linter when the project provides one.
7. Apply naming rules consistently to new code, but do not rename public APIs, database fields, or serialized properties without checking compatibility.

The best standard is one the team understands, applies consistently, and can enforce with project tooling.
