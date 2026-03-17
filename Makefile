install:
	pip install -r requirements.txt

clean:
	rm -rf data/staging/* data/cleaned/* data/reports/*

profile:
	python3 scripts/profile_workbook.py

clean-sales:
	python3 scripts/clean_sales.py

clean-exposure:
	python3 scripts/clean_exposure.py

merge:
	python3 scripts/merge_outputs.py

validate:
	python3 scripts/validate_outputs.py

export:
	python3 scripts/export_handoff.py

member-coupon:
	python3 scripts/process_member_coupon.py
