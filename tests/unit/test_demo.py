import json

from kurort_ai.__main__ import main


def test_demo_runs(capsys):
    main()
    payload = json.loads(capsys.readouterr().out)
    assert payload["items"] and payload["model_version"]
