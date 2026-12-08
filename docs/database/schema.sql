-- Name: pg_stat_statements; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pg_stat_statements WITH SCHEMA public;


--
-- Name: EXTENSION pg_stat_statements; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION pg_stat_statements IS 'track planning and execution statistics of all SQL statements executed';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: jobs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.jobs (
    job_id text NOT NULL,
    title text NOT NULL,
    company text NOT NULL,
    location text,
    work_type text DEFAULT 'unknown'::text NOT NULL,
    employment_type text DEFAULT 'unknown'::text NOT NULL,
    remote_eligibility text DEFAULT 'unclear'::text NOT NULL,
    salary text,
    skills_matched text[] DEFAULT '{}'::text[] NOT NULL,
    skills_missing text[] DEFAULT '{}'::text[] NOT NULL,
    match_score numeric(4,1),
    match_tier text DEFAULT 'unscored'::text NOT NULL,
    scoring_version integer,
    match_breakdown jsonb,
    recommended_action text,
    source text NOT NULL,
    job_url text NOT NULL,
    date_posted date,
    application_deadline date,
    first_seen timestamp with time zone NOT NULL,
    last_seen timestamp with time zone NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    is_repost boolean DEFAULT false NOT NULL,
    description_excerpt text DEFAULT ''::text NOT NULL,
    checklist text,
    application_status text DEFAULT 'New'::text NOT NULL,
    published_at timestamp with time zone NOT NULL,
    search tsvector GENERATED ALWAYS AS (to_tsvector('english'::regconfig, ((((title || ' '::text) || company) || ' '::text) || description_excerpt))) STORED,
    profile text NOT NULL,
    CONSTRAINT jobs_application_status_allowed CHECK ((application_status = ANY (ARRAY['New'::text, 'Saved'::text, 'Applied'::text, 'Interview'::text, 'Offer'::text, 'Rejected'::text, 'Ignored'::text]))),
    CONSTRAINT jobs_job_url_check CHECK ((job_url ~* '^https?://'::text)),
    CONSTRAINT jobs_match_score_range CHECK (((match_score IS NULL) OR ((match_score >= (0)::numeric) AND (match_score <= (100)::numeric)))),
    CONSTRAINT jobs_match_tier_check CHECK ((match_tier = ANY (ARRAY['top'::text, 'strong'::text, 'potential'::text, 'weak'::text, 'unscored'::text]))),
    CONSTRAINT jobs_profile_format CHECK ((profile ~ '^[a-z][a-z0-9_]{0,23}$'::text))
);


--
-- Name: publish_meta; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.publish_meta (
    published_at timestamp with time zone NOT NULL,
    job_count integer NOT NULL,
    sheet_rows integer NOT NULL,
    profile text NOT NULL
);


--
-- Name: schema_migrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_migrations (
    version text NOT NULL,
    applied_at timestamp with time zone DEFAULT now() NOT NULL,
    checksum text
);


--
-- Name: jobs jobs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_pkey PRIMARY KEY (profile, job_id);


--
-- Name: publish_meta publish_meta_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.publish_meta
    ADD CONSTRAINT publish_meta_pkey PRIMARY KEY (profile);


--
-- Name: schema_migrations schema_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_migrations
    ADD CONSTRAINT schema_migrations_pkey PRIMARY KEY (version);


--
-- Name: jobs_deadline_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_deadline_idx ON public.jobs USING btree (application_deadline);


--
-- Name: jobs_profile_first_seen_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_profile_first_seen_idx ON public.jobs USING btree (profile, first_seen DESC);


--
-- Name: jobs_profile_score_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_profile_score_idx ON public.jobs USING btree (profile, match_score DESC NULLS LAST);


--
-- Name: jobs_profile_tier_score_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_profile_tier_score_idx ON public.jobs USING btree (profile, match_tier, match_score DESC NULLS LAST);


--
-- Name: jobs_search_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_search_idx ON public.jobs USING gin (search);


--
-- Name: jobs_skills_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_skills_idx ON public.jobs USING gin (skills_matched);


--
-- Name: jobs_source_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX jobs_source_idx ON public.jobs USING btree (source);
