"""Tests for git operations module."""

import os
import subprocess
from datetime import date

from openrail_metrics.git_ops import extract_commits, sanitize_repo_name


def test_sanitize_repo_name():
    assert sanitize_repo_name("https://github.com/org/repo.git") == "github_com_org_repo"
    assert sanitize_repo_name("https://gitlab.com/user/project.git") == "gitlab_com_user_project"
    assert sanitize_repo_name("git@github.com:org/repo.git") == "git_github_com_org_repo"


def _commit(repo, when, message):
    env = {**os.environ,
           'GIT_AUTHOR_DATE': when, 'GIT_COMMITTER_DATE': when,
           'GIT_AUTHOR_NAME': 'A', 'GIT_AUTHOR_EMAIL': 'a@example.org',
           'GIT_COMMITTER_NAME': 'A', 'GIT_COMMITTER_EMAIL': 'a@example.org'}
    subprocess.run(['git', '-C', str(repo), 'commit', '--allow-empty', '-q', '-m', message],
                   check=True, env=env)


def test_extract_commits_covers_whole_first_and_last_day(tmp_path):
    subprocess.run(['git', 'init', '-q', '-b', 'main', str(tmp_path)], check=True)
    _commit(tmp_path, '2026-08-31T23:30:00+00:00', 'day before')
    _commit(tmp_path, '2026-09-01T00:05:00+00:00', 'first day, early')
    _commit(tmp_path, '2026-11-30T23:55:00+00:00', 'last day, late')
    _commit(tmp_path, '2026-12-01T00:10:00+00:00', 'day after')

    commits = extract_commits(tmp_path, date(2026, 9, 1), date(2026, 11, 30), ['main'])

    assert sorted(c['date'][:10] for c in commits) == ['2026-09-01', '2026-11-30']
