"""Tests for graphics module."""

import matplotlib.pyplot as plt
import pytest

from openrail_metrics import graphics


@pytest.fixture
def saved_axes(monkeypatch):
    """Capture the axes of each figure at the moment it is saved."""
    captured = []

    def fake_savefig(*args, **kwargs):
        captured.append(plt.gcf().axes[0])

    monkeypatch.setattr(plt, 'savefig', fake_savefig)
    return captured


def _metrics():
    return {'projects': {'p': {
        'commits': 113,
        'monthly': {'2026-10': 54, '2026-11': 113},
        'monthly_by_org': {'2026-10': {'SBB': 53, 'ÖBB': 1}, '2026-11': {'SBB': 63, 'Bot': 50}},
    }}}


def test_heatmap_has_no_project_axis_label(saved_axes, tmp_path):
    projects = [{'id': 'p', 'name': 'P'}]
    graphics.generate_activity_heatmap(_metrics(), projects, tmp_path / 'h.png', months=2)
    assert saved_axes[0].get_ylabel() == ''


def test_stacked_chart_leaves_space_above_highest_bar(saved_axes, tmp_path):
    graphics.generate_project_org_stacked_chart('p', 'P', _metrics(), tmp_path / 't.png', months=2)
    assert saved_axes[0].get_ylim()[1] >= 113 * 1.05
