## Contributing

Thanks for trying Agent Board! Bug reports and ideas are very welcome.

## Report a problem

Open an Issue and fill in the template. Please mention which MCP app you used. Don't paste passwords or private code.


## Change the code

Fork the repo and clone your fork.
Run `uv sync`, then `uv run test_board.py`. It should print `All tests passed`.
Make your change in `server.py` and add a check for it in `test_board.py`.
Run the tests again, then open a pull request that says what changed and why.


Keep it small and simple: this project is meant to be easy to read.
