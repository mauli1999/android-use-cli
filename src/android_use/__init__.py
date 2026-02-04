"""android_use package

Expose the Typer `app` object at package level so scripts can use
`from android_use import app` and avoid leaving an empty package file.
"""

from .__main__ import app

__all__ = ["app"]
