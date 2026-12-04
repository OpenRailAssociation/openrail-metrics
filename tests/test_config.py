"""Tests for config module."""

from pathlib import Path
from datetime import date

import pytest

from openrail_metrics.config import (
    counting_start, first_full_month, load_config, load_projects,
)
import tempfile
import yaml


def test_load_config():
    projects_data = {
        'projects': [
            {'id': 'test-proj', 'name': 'Test Project', 'stage': 'qualified', 'repos': ['https://github.com/test/repo.git']}
        ]
    }
    
    report_data = {
        'report': {
            'title': 'Test Report',
            'quarter': '2025Q4',
            'from': '2025-12-01',
            'to': '2026-02-28',
            'issue_date': '2026-03-15'
        }
    }
    
    with tempfile.TemporaryDirectory() as tmpdir:
        projects_path = Path(tmpdir) / 'projects.yml'
        report_path = Path(tmpdir) / 'report.yml'
        
        projects_path.write_text(yaml.dump(projects_data))
        report_path.write_text(yaml.dump(report_data))
        
        config = load_config(projects_path, report_path)
        
        assert len(config.projects) == 1
        assert config.projects[0]['id'] == 'test-proj'
        assert config.quarter == '2025Q4'
        assert str(config.from_date) == '2025-12-01'
        assert str(config.to_date) == '2026-02-28'


def _write_projects(tmp_path, project):
    path = tmp_path / 'projects.yml'
    path.write_text(yaml.dump({'projects': [project]}))
    return path


def _project(**extra):
    return {'id': 'p', 'name': 'P', 'stage': 'onboarded', 'repos': ['https://x/r.git'], **extra}


def test_first_full_month_after_joining_mid_month():
    assert first_full_month(date(2026, 6, 10)) == date(2026, 7, 1)


def test_first_full_month_when_joining_on_first_day():
    assert first_full_month(date(2026, 6, 1)) == date(2026, 6, 1)


def test_first_full_month_wraps_year():
    assert first_full_month(date(2025, 12, 31)) == date(2026, 1, 1)


def test_counting_start_without_joined_is_window_start():
    assert counting_start(_project(), date(2025, 9, 1)) == date(2025, 9, 1)


def test_counting_start_uses_join_when_later_than_window():
    project = _project(joined=date(2026, 6, 10))
    assert counting_start(project, date(2025, 9, 1)) == date(2026, 7, 1)


def test_counting_start_uses_window_when_join_is_earlier():
    project = _project(joined=date(2024, 2, 2))
    assert counting_start(project, date(2025, 9, 1)) == date(2025, 9, 1)


def test_load_projects_accepts_joined_and_transitions(tmp_path):
    project = _project(
        stage='qualified',
        joined=date(2024, 2, 2),
        transitions=[{'stage': 'qualified', 'date': date(2025, 2, 25)}],
    )
    projects = load_projects(_write_projects(tmp_path, project))
    assert projects[0]['joined'] == date(2024, 2, 2)


def test_load_projects_rejects_non_date_joined(tmp_path):
    with pytest.raises(ValueError, match='joined'):
        load_projects(_write_projects(tmp_path, _project(joined='soon')))


def test_load_projects_rejects_transition_before_join(tmp_path):
    project = _project(
        stage='qualified', joined=date(2024, 2, 2),
        transitions=[{'stage': 'qualified', 'date': date(2023, 1, 1)}],
    )
    with pytest.raises(ValueError, match='transition'):
        load_projects(_write_projects(tmp_path, project))


def test_load_projects_rejects_unordered_transitions(tmp_path):
    project = _project(
        stage='qualified', joined=date(2024, 2, 2),
        transitions=[
            {'stage': 'qualified', 'date': date(2025, 5, 1)},
            {'stage': 'qualified', 'date': date(2025, 2, 1)},
        ],
    )
    with pytest.raises(ValueError, match='transition'):
        load_projects(_write_projects(tmp_path, project))


def test_load_projects_rejects_transitions_not_ending_in_current_stage(tmp_path):
    project = _project(
        stage='onboarded', joined=date(2024, 2, 2),
        transitions=[{'stage': 'qualified', 'date': date(2025, 2, 25)}],
    )
    with pytest.raises(ValueError, match='stage'):
        load_projects(_write_projects(tmp_path, project))


def test_load_projects_rejects_transitions_without_joined(tmp_path):
    project = _project(transitions=[{'stage': 'onboarded', 'date': date(2025, 2, 25)}])
    with pytest.raises(ValueError, match='joined'):
        load_projects(_write_projects(tmp_path, project))
