from app.sources.disabled import DisabledConnector


class LinkedInSource(DisabledConnector):
    def __init__(self) -> None:
        super().__init__("linkedin", "Authentication and anti-bot bypass are not permitted")


class IndeedSource(DisabledConnector):
    def __init__(self) -> None:
        super().__init__("indeed", "Scraping is disabled; use permitted feeds only")


class NaukriSource(DisabledConnector):
    def __init__(self) -> None:
        super().__init__("naukri", "Authentication and anti-bot bypass are not permitted")


class CompanyCareersSource(DisabledConnector):
    def __init__(self) -> None:
        super().__init__("company-careers", "Configure a permitted public career page feed")


class PublicJobBoardsSource(DisabledConnector):
    def __init__(self) -> None:
        super().__init__("public-job-boards", "Configure a permitted public job feed")