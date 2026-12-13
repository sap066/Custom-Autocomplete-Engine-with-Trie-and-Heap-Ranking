# Custom Autocomplete Engine — Trie + Max-Heap

A beginner-friendly local web application for the Data Structures project.

## Features

- Trie insertion and prefix-based word retrieval.
- Max-heap ranking (Python `heapq` with negative priorities) to return the top 5 suggestions.
- Hash map (`user_id -> recent searches`) for simple personalization.
- Instant browser suggestions while typing (100 ms debounce).
- Sample frequency dataset in `data/words.json`.
- Automated unit tests.

## Requirements

- Python 3.10 or newer
- Visual Studio Code
- Internet connection only for the first Flask installation

## Run in VS Code on Windows

1. Extract the ZIP file.
2. Open VS Code → **File → Open Folder** → select `autocomplete_trie_heap`.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

5. Install Flask:

   ```powershell
   .venv\\Scripts\\python.exe -m pip install -r requirements.txt
   ```

6. Start the app:

   ```powershell
   .venv\\Scripts\\python.exe app.py
   ```

7. Open this address in your browser:

   `http://127.0.0.1:5000`

**Important:** These commands do not require activating the virtual environment, so they avoid the PowerShell script-execution-policy error (`Activate.ps1 cannot be loaded`).

### Optional: activate the environment

If you want the `( .venv )` indicator in your terminal, use Command Prompt terminal and run:

```bat
.venv\\Scripts\\activate.bat
```

Or, in PowerShell for only the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\\.venv\\Scripts\\Activate.ps1
```

## Run the tests

Open a second terminal in the project folder and run:

```powershell
.venv\\Scripts\\python.exe -m unittest discover -s tests -v
```

## How to demonstrate

1. Open the web app.
2. Keep the demo user ID as `user101`.
3. Type `app`, `pro`, `data`, or `py` and show the top 5 ranked suggestions.
4. Click a suggestion. It is saved in that user's recent-search history.
5. Type the same prefix again. A matching recent word receives a small personalization bonus and is marked **For you**.
6. Change the user ID to `student2` to show that user histories are separate.

## Project structure

```text
autocomplete_trie_heap/
├── app.py
├── autocomplete_engine.py
├── data/
│   └── words.json
├── static/
│   ├── script.js
│   └── style.css
├── templates/
│   └── index.html
├── tests/
│   └── test_engine.py
├── requirements.txt
└── README.md
```

## Algorithm and complexity

Let `L` be the prefix length, `M` the number of words below the prefix node, and `K` the number of requested suggestions.

- Insert a word of length `N`: `O(N)` expected time using dictionary child maps.
- Find the prefix node: `O(L)`.
- Collect matching words: `O(total characters visited in the matching subtree)`.
- Heap ranking: `O(M log M)` in this straightforward educational version; popping top K is `O(K log M)`.
- User history lookup: average `O(1)` hash-map lookup; checking membership in the recent-history set is average `O(1)`.

For a very large production dictionary, maintain a bounded top-K heap while traversing, or cache top suggestions at trie nodes. This demo deliberately keeps the traversal and heap-ranking steps visible for learning.

## Notes and limitations

- Frequencies are sample demonstration data, not live search-engine statistics.
- Search history is stored in server memory only; restarting the app clears it.
- This project is intended for local classroom demonstration, not public deployment.
