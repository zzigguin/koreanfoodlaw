# Korean Food & Farm Law

Korea's food and farm laws, explained in plain English. One law per page.

- New page: add `_posts/YYYY-MM-DD-slug.html` with the same front matter as the existing files (`title`, `subtitle`, `date`, `topic`, `law_en`, `law_ko`, `act_no`, `effective`). `topic` is an id from `_data/topics.yml`.
- When a law is amended: edit its page, update `act_no` and `effective`, and add `checked: YYYY-MM-DD`.
- `scripts/import_substack.py` copies older posts from the Substack version and never overwrites existing files.
- Custom domain: set `url`, empty `baseurl`, set `preview: false` in `_config.yml`, and add a `CNAME` file.
