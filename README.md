# SameScene

**Different minds. One shared vision.**

Built for the **Hack the Future** hackathon.

**Live demo:** _paste your link here_

## The problem
A client says, "I just need a simple website." The client and the builder each picture something different, and the gap often shows up only after the work is done. The result is rework, delays and frustration.

## Our solution
SameScene helps both sides agree on what will be built before work starts.

1. **Guess:** the builder pastes the client's message and locks in a guess for each question.
2. **Client answers:** the client opens a private link and answers without seeing the guesses.
3. **Settle:** the two compare answers and resolve every difference.
4. **Story check:** the client confirms how each agreed item should work.
5. **Approve:** the builder approves the final brief, which can be printed or saved as a PDF.

A later request can be checked against the brief to see whether its topic was already covered.

## Features
- Builder accounts with hashed passwords
- Private client link with no client sign-up
- Guesses stay hidden until the client has answered
- Each item labelled Confirmed, Assumed, Missing or Conflicting
- English and Hindi interface
- Optional AI detection of unclear topics (Gemini), with a built-in phrase list as the default

## Tech stack
| Part | Technology |
|---|---|
| Frontend | HTML, CSS, vanilla JavaScript |
| Backend | Python standard library (`http.server`, WSGI) |
| Database | SQLite |
| Security | PBKDF2 password hashing, session tokens |
| AI (optional) | Google Gemini API |

No packages need to be installed.

## Run it locally
You need Python 3.8 or newer.

```
python app.py
```

Then open http://localhost:8000.

To try it, create an account, add a project, lock your guesses, and open the client link in a private window.

To turn on AI detection, set the `GEMINI_API_KEY` environment variable. Never put the key in the code.

## Tests
```
python test.py
```

## Project structure
```
app.py        Server, API and database
topics.py     Questions and options
wsgi.py       Entry point for hosting
test.py       End-to-end flow test
static/       Website pages, styles and script
```

## Future scope
- Email or WhatsApp notifications when the client responds
- Question sets for design, app and event projects
- Change history for each brief

## Team
**TECH-RRIFIC** (IGDTUW)

| Member | Role |
|---|---|
| Akshita Mishra | Lead, AI |
| Aashi Yadav | Frontend |
| Akshita Maheshwari | Backend |
| Himanshi Ranga | UX, testing |
