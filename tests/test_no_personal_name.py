"""No person's name on the docs site or in a picture.

The user asked that their name not appear on anything the site shows:
docs pages, style manifests (titles, summaries, captions), READMEs, and
the titles and labels drawn into the renders, which come from the scene
files and the notes of Mason and arch files. This test reads every file
git tracks and fails on the name, whatever its case. Left out: the GitHub
account name in the repository's addresses (mkdocs.yml, the code owners
file, the Actions note, the agent skill), which is the repository's
address and not shown as text, and CLAUDE.md, the agents' own notes.

    python -m pytest -q tests/test_no_personal_name.py
"""
import codecs
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = codecs.decode('qrerx', 'rot13')                       # spelt here so this file passes itself
ACCOUNT = NAME + 'winters'                                    # the repository owner's GitHub account
SKIP = {'CLAUDE.md'}
TEXT = ('.md', '.toml', '.py', '.json', '.yaml', '.yml', '.mason', '.arch', '.txt', '.html', '.css', '.js', '')


def tracked():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [p for p in out.splitlines() if p not in SKIP and os.path.splitext(p)[1] in TEXT]


class NoPersonalName(unittest.TestCase):
    def test_no_file_names_the_user(self):
        hits = []
        pat = re.compile(NAME, re.I)
        for rel in tracked():
            path = os.path.join(ROOT, rel)
            if NAME in rel.lower():
                hits.append(f'{rel}: in the file name')
            if not os.path.isfile(path):
                continue
            with open(path, encoding='utf-8', errors='replace') as f:
                for n, line in enumerate(f, 1):
                    if pat.search(line.lower().replace(ACCOUNT, '')):
                        hits.append(f'{rel}:{n}: {line.strip()[:100]}')
        self.assertEqual(hits, [], 'a name the site must not show:\n' + '\n'.join(hits))


if __name__ == '__main__':
    unittest.main()
