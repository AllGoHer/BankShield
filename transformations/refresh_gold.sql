BEGIN;

CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS analytics.gold_transaction_metrics (
    metric_date DATE NOT NULL,
    channel TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    currency CHAR(3) NOT NULL,
    transaction_count BIGINT NOT NULL,
    approved_count BIGINT NOT NULL,
    declined_count BIGINT NOT NULL,
    fraud_label_count BIGINT NOT NULL,
    total_amount NUMERIC(20,2) NOT NULL,
    average_amount NUMERIC(20,2),
    unique_customers BIGINT NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (metric_date, channel, transaction_type, currency)
);

CREATE TABLE IF NOT EXISTS analytics.gold_risk_metrics (
    metric_date DATE NOT NULL,
    channel TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    decision TEXT NOT NULL,
    decision_count BIGINT NOT NULL,
    average_risk_score NUMERIC(10,2),
    maximum_risk_score SMALLINT,
    total_amount NUMERIC(20,2) NOT NULL,
    transaction_count BIGINT NOT NULL,
    unique_customers BIGINT NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (metric_date, channel, risk_level, decision)
);

CREATE TABLE IF NOT EXISTS analytics.gold_fraud_evaluation (
    metric_date DATE NOT NULL,
    channel TEXT NOT NULL,
    total_transactions BIGINT NOT NULL,
    actual_fraud BIGINT NOT NULL,
    matched_decisions BIGINT NOT NULL,
    flagged_transactions BIGINT NOT NULL,
    true_positives BIGINT NOT NULL,
    false_positives BIGINT NOT NULL,
    false_negatives BIGINT NOT NULL,
    true_negatives BIGINT NOT NULL,
    precision NUMERIC(10,4),
    recall NUMERIC(10,4),
    accuracy NUMERIC(10,4),
    generated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (metric_date, channel)
);

TRUNCATE TABLE
    analytics.gold_transaction_metrics,
    analytics.gold_risk_metrics,
    analytics.gold_fraud_evaluation;

-- GOLD 1: TRANSACTION METRICS

INSERT INTO analytics.gold_transaction_metrics (
    metric_date, channel, transaction_type, currency,
    transaction_count, approved_count, declined_count,
    fraud_label_count, total_amount, average_amount,
    unique_customers, generated_at
)
SELECT
    (event_timestamp AT TIME ZONE 'UTC')::DATE,
    channel,
    transaction_type,
    currency,
    COUNT(*),
    COUNT(*) FILTER (WHERE transaction_status = 'APPROVED'),
    COUNT(*) FILTER (WHERE transaction_status = 'DECLINED'),
    COUNT(*) FILTER (WHERE ground_truth_is_fraud = 1),
    COALESCE(SUM(amount), 0),
    AVG(amount),
    COUNT(DISTINCT customer_id),
    NOW()
FROM core.transactions
GROUP BY 1, 2, 3, 4;

-- GOLD 2: RISK METRICS

INSERT INTO analytics.gold_risk_metrics (
    metric_date, channel, risk_level, decision,
    decision_count, average_risk_score, maximum_risk_score,
    total_amount, transaction_count, unique_customers,
    generated_at
)
SELECT
    (created_at AT TIME ZONE 'UTC')::DATE,
    channel,
    risk_level,
    decision,
    COUNT(*),
    AVG(risk_score),
    MAX(risk_score),
    COALESCE(SUM(total_amount), 0),
    COALESCE(SUM(transaction_count), 0),
    COUNT(DISTINCT customer_id),
    NOW()
FROM risk.decisions
GROUP BY 1, 2, 3, 4;

-- GOLD 3: RETROSPECTIVE FRAUD EVALUATION
-- A transaction is flagged when its matching risk-window
-- decision is anything other than APPROVE.

WITH transaction_decisions AS (
    SELECT
        t.transaction_id,
        t.event_timestamp,
        t.channel,
        t.ground_truth_is_fraud,
        d.decision_id,
        d.decision,
        d.risk_score
    FROM core.transactions t
    LEFT JOIN LATERAL (
        SELECT
            rd.decision_id,
            rd.decision,
            rd.risk_score
        FROM risk.decisions rd
        WHERE rd.customer_id = t.customer_id
          AND rd.channel = t.channel
          AND t.event_timestamp >= rd.window_start
          AND t.event_timestamp < rd.window_end
        ORDER BY rd.risk_score DESC, rd.created_at DESC
        LIMIT 1
    ) d ON TRUE
    WHERE t.ground_truth_is_fraud IN (0, 1)
),
confusion AS (
    SELECT
        (event_timestamp AT TIME ZONE 'UTC')::DATE AS metric_date,
        channel,
        COUNT(*) AS total_transactions,
        COUNT(*) FILTER (
            WHERE ground_truth_is_fraud = 1
        ) AS actual_fraud,
        COUNT(*) FILTER (
            WHERE decision_id IS NOT NULL
        ) AS matched_decisions,
        COUNT(*) FILTER (
            WHERE decision IS NOT NULL AND decision <> 'APPROVE'
        ) AS flagged_transactions,
        COUNT(*) FILTER (
            WHERE ground_truth_is_fraud = 1
              AND decision IS NOT NULL
              AND decision <> 'APPROVE'
        ) AS tp,
        COUNT(*) FILTER (
            WHERE ground_truth_is_fraud = 0
              AND decision IS NOT NULL
              AND decision <> 'APPROVE'
        ) AS fp,
        COUNT(*) FILTER (
            WHERE ground_truth_is_fraud = 1
              AND (decision IS NULL OR decision = 'APPROVE')
        ) AS fn,
        COUNT(*) FILTER (
            WHERE ground_truth_is_fraud = 0
              AND (decision IS NULL OR decision = 'APPROVE')
        ) AS tn
    FROM transaction_decisions
    GROUP BY 1, 2
)
INSERT INTO analytics.gold_fraud_evaluation (
    metric_date, channel, total_transactions, actual_fraud,
    matched_decisions, flagged_transactions,
    true_positives, false_positives,
    false_negatives, true_negatives,
    precision, recall, accuracy, generated_at
)
SELECT
    metric_date,
    channel,
    total_transactions,
    actual_fraud,
    matched_decisions,
    flagged_transactions,
    tp,
    fp,
    fn,
    tn,
    tp::NUMERIC / NULLIF(tp + fp, 0),
    tp::NUMERIC / NULLIF(tp + fn, 0),
    (tp + tn)::NUMERIC / NULLIF(total_transactions, 0),
    NOW()
FROM confusion;

COMMIT;
