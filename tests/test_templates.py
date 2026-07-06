import pytest
from doctotex.templates.registry import get_template, TEMPLATE_REGISTRY, ConferenceTemplate

def test_get_template_success():
    template = get_template("article")
    assert isinstance(template, ConferenceTemplate)
    assert template.name == "article"
    assert "booktabs" in template.packages

def test_get_template_unknown():
    with pytest.raises(ValueError, match="Unknown template: 'unknown'. Available:"):
        get_template("unknown")

def test_registry_has_expected_templates():
    assert "article" in TEMPLATE_REGISTRY
    assert "neurips" in TEMPLATE_REGISTRY
    assert "iclr" in TEMPLATE_REGISTRY
