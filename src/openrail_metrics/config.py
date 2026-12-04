"""Configuration loading and validation."""

import yaml
from pathlib import Path
from datetime import date
from typing import List, Dict, Any


class Config:
    """Configuration container."""

    def __init__(self, projects: List[Dict], report: Dict, org_colors: Dict[str, str] = None):
        self.projects = projects
        self.report = report
        self.org_colors = org_colors or {}

    @property
    def from_date(self) -> date:
        return self.report['from']

    @property
    def to_date(self) -> date:
        return self.report['to']

    @property
    def quarter(self) -> str:
        return self.report['quarter']


def first_full_month(joined: date) -> date:
    """First day of the first full month on or after the join date.

    Joining on the 1st makes that month a full one; any later day pushes
    the start to the 1st of the next month.
    """
    if joined.day == 1:
        return joined
    if joined.month == 12:
        return date(joined.year + 1, 1, 1)
    return date(joined.year, joined.month + 1, 1)


def counting_start(project: Dict[str, Any], window_start: date) -> date:
    """Date from which a project's commits are counted.

    Commits count from the first full month after the project joined, but
    never before the start of the extraction window. Projects without a
    `joined` date are counted for the whole window.
    """
    joined = project.get('joined')
    if joined is None:
        return window_start
    return max(window_start, first_full_month(joined))


def _validate_project_dates(project: Dict[str, Any]) -> None:
    """Validate the optional `joined` and `transitions` fields of a project."""
    pid = project.get('id', '?')
    joined = project.get('joined')
    transitions = project.get('transitions')

    if joined is not None and not isinstance(joined, date):
        raise ValueError(f"Project {pid}: 'joined' must be a date (YYYY-MM-DD), got {joined!r}")
    if not transitions:
        return
    if joined is None:
        raise ValueError(f"Project {pid}: 'transitions' requires 'joined'")

    previous = joined
    for t in transitions:
        when = t.get('date')
        if not isinstance(when, date):
            raise ValueError(f"Project {pid}: transition date must be a date (YYYY-MM-DD), got {when!r}")
        if when <= previous:
            raise ValueError(
                f"Project {pid}: transition to {t.get('stage')} on {when} must be after {previous}")
        previous = when
    if transitions[-1].get('stage') != project.get('stage'):
        raise ValueError(
            f"Project {pid}: last transition stage {transitions[-1].get('stage')!r} "
            f"does not match current stage {project.get('stage')!r}")


def load_projects(path: Path) -> List[Dict[str, Any]]:
    """Load projects configuration."""
    with open(path) as f:
        data = yaml.safe_load(f)
    for project in data['projects']:
        _validate_project_dates(project)
    return data['projects']


def load_org_colors(path: Path) -> Dict[str, str]:
    """Load organization colors configuration."""
    with open(path) as f:
        data = yaml.safe_load(f)
    return data.get('org_colors', {})


def load_report(path: Path) -> Dict[str, Any]:
    """Load report configuration."""
    with open(path) as f:
        return yaml.safe_load(f)['report']


def load_config(projects_path: Path, report_path: Path) -> Config:
    """Load complete configuration."""
    projects = load_projects(projects_path)
    report = load_report(report_path)
    org_colors = load_org_colors(projects_path)
    return Config(projects, report, org_colors)
