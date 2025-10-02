from sqs_to_email_lambda.template_renderer import SimpleVelocityRenderer


def test_render_basic_template():
    template = """<h1>$subject</h1>\n<ul>\n#foreach( $item in $properties )\n<li>$item</li>\n#end\n</ul>"""
    ctx = {
        "subject": "Test Subject",
        "properties": [
            {"Key1": "Val1"},
            {"A": 1, "B": 2},
        ],
    }
    r = SimpleVelocityRenderer().render(template, ctx)
    # Ensure subject substituted
    assert "<h1>Test Subject</h1>" in r
    # Ensure properties lines
    assert "<li>Key1: Val1</li>" in r
    # Combined dict entries order preserved
    assert "<li>A: 1, B: 2</li>" in r
