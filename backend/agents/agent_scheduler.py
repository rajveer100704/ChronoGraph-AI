"""
ChronoGraph AI — Agent Scheduler
Celery Beat configuration for autonomous research tasks.
"""
from celery.schedules import crontab
from backend.workers.celery_app import celery_app

celery_app.conf.beat_schedule = {
    "discover-new-documents": {
        "task": "agents.discover_documents",
        "schedule": crontab(minute=0, hour=0), # Daily at midnight
    },
    "analyze-graph-structure": {
        "task": "agents.analyze_graph",
        "schedule": crontab(minute=0, hour="*/12"), # Every 12 hours
    },
    "detect-emerging-trends": {
        "task": "agents.detect_trends",
        "schedule": crontab(minute=0, hour=0), # Daily
    },
    "generate-weekly-intelligence-reports": {
        "task": "agents.generate_weekly_reports",
        "schedule": crontab(minute=0, hour=0, day_of_week="monday"), # Weekly
    },
}
