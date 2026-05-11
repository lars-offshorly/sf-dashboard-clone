lint:
	black . --exclude=venv && flake8 --count && mypy . && pylint core v1
