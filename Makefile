.PHONY: start
start:
	uvx --with-editable . streamlit run hatchery/app.py \
		--server.address 127.0.0.1 --server.headless true \
		--browser.gatherUsageStats false --server.runOnSave true
