--
-- PostgreSQL database dump
--

-- Dumped from database version 16.4 (Homebrew)
-- Dumped by pg_dump version 16.4 (Homebrew)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: holdings; Type: TABLE; Schema: public; Owner: xiranlu
--

CREATE TABLE public.holdings (
    id integer NOT NULL,
    user_id integer NOT NULL,
    symbol text NOT NULL,
    shares integer NOT NULL,
    average_cost numeric(6,2) NOT NULL,
    CONSTRAINT holdings_shares_check CHECK ((shares > 0))
);


ALTER TABLE public.holdings OWNER TO xiranlu;

--
-- Name: holdings_id_seq; Type: SEQUENCE; Schema: public; Owner: xiranlu
--

CREATE SEQUENCE public.holdings_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.holdings_id_seq OWNER TO xiranlu;

--
-- Name: holdings_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: xiranlu
--

ALTER SEQUENCE public.holdings_id_seq OWNED BY public.holdings.id;


--
-- Name: transactions; Type: TABLE; Schema: public; Owner: xiranlu
--

CREATE TABLE public.transactions (
    id integer NOT NULL,
    holding_id integer NOT NULL,
    symbol text NOT NULL,
    price numeric(6,2) NOT NULL,
    shares integer NOT NULL,
    transact_type character varying(4) NOT NULL,
    transacted timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    memo text,
    CONSTRAINT transactions_transact_type_check CHECK (((transact_type)::text = ANY ((ARRAY['Buy'::character varying, 'Sell'::character varying])::text[])))
);


ALTER TABLE public.transactions OWNER TO xiranlu;

--
-- Name: transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: xiranlu
--

CREATE SEQUENCE public.transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.transactions_id_seq OWNER TO xiranlu;

--
-- Name: transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: xiranlu
--

ALTER SEQUENCE public.transactions_id_seq OWNED BY public.transactions.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: xiranlu
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username text NOT NULL,
    hash text NOT NULL,
    cash numeric(7,2) DEFAULT 10000.00 NOT NULL
);


ALTER TABLE public.users OWNER TO xiranlu;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: xiranlu
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO xiranlu;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: xiranlu
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: holdings id; Type: DEFAULT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.holdings ALTER COLUMN id SET DEFAULT nextval('public.holdings_id_seq'::regclass);


--
-- Name: transactions id; Type: DEFAULT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.transactions ALTER COLUMN id SET DEFAULT nextval('public.transactions_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: holdings; Type: TABLE DATA; Schema: public; Owner: xiranlu
--

INSERT INTO public.holdings VALUES (30, 2, 'BA', 1, 157.89);
INSERT INTO public.holdings VALUES (23, 2, 'AAL', 3, 10.85);
INSERT INTO public.holdings VALUES (19, 2, 'NFLX', 3, 669.54);
INSERT INTO public.holdings VALUES (22, 2, 'AAPL', 6, 222.28);
INSERT INTO public.holdings VALUES (32, 2, 'GOOG', 3, 152.69);
INSERT INTO public.holdings VALUES (29, 2, 'AFRM', 3, 38.61);
INSERT INTO public.holdings VALUES (33, 2, 'Z', 4, 53.71);
INSERT INTO public.holdings VALUES (21, 2, 'META', 3, 504.54);
INSERT INTO public.holdings VALUES (24, 2, 'MSFT', 1, 404.83);
INSERT INTO public.holdings VALUES (25, 2, 'MCD', 1, 290.11);
INSERT INTO public.holdings VALUES (26, 2, 'GME', 1, 24.00);
INSERT INTO public.holdings VALUES (28, 2, 'AMZN', 1, 172.42);
INSERT INTO public.holdings VALUES (27, 2, 'NVDA', 2, 103.71);


--
-- Data for Name: transactions; Type: TABLE DATA; Schema: public; Owner: xiranlu
--

INSERT INTO public.transactions VALUES (69, 22, 'AAPL', 222.13, 2, 'Sell', '2025-02-16 00:31:03.599779', '');
INSERT INTO public.transactions VALUES (71, 32, 'GOOG', 152.69, 3, 'Buy', '2025-02-16 00:33:13.880876', '');
INSERT INTO public.transactions VALUES (72, 32, 'GOOG', 152.68, 1, 'Buy', '2025-02-16 15:34:39.720107', '');
INSERT INTO public.transactions VALUES (52, 27, 'NVDA', 103.77, 1, 'Buy', '2025-02-15 21:33:42.976481', 'looking good');
INSERT INTO public.transactions VALUES (60, 22, 'AAPL', 221.53, 5, 'Sell', '2025-02-15 21:36:32.01968', '');
INSERT INTO public.transactions VALUES (73, 22, 'AAPL', 222.20, 1, 'Buy', '2025-02-16 23:13:02.568042', '');
INSERT INTO public.transactions VALUES (74, 22, 'AAPL', 221.36, 3, 'Sell', '2025-02-16 23:13:18.64858', '');
INSERT INTO public.transactions VALUES (76, 22, 'AAPL', 222.53, 2, 'Buy', '2025-02-16 23:14:53.853165', '');
INSERT INTO public.transactions VALUES (75, 22, 'AAPL', 221.25, 1, 'Sell', '2025-02-16 23:14:36.353648', 'not looking good..');
INSERT INTO public.transactions VALUES (59, 22, 'AAPL', 222.93, 10, 'Buy', '2025-02-15 21:36:21.306001', 'test redirect');
INSERT INTO public.transactions VALUES (77, 33, 'Z', 53.80, 3, 'Buy', '2025-02-17 00:08:09.521788', '');
INSERT INTO public.transactions VALUES (68, 19, 'NFLX', 666.19, 1, 'Buy', '2025-02-16 00:29:17.721414', 'growing fast!');
INSERT INTO public.transactions VALUES (78, 32, 'GOOG', 152.74, 1, 'Sell', '2025-02-17 00:10:08.780466', '');
INSERT INTO public.transactions VALUES (79, 29, 'AFRM', 38.61, 2, 'Buy', '2025-02-17 00:10:58.994854', '');
INSERT INTO public.transactions VALUES (83, 33, 'Z', 53.42, 1, 'Buy', '2025-02-17 01:18:23.020074', '');
INSERT INTO public.transactions VALUES (49, 27, 'NVDA', 103.64, 1, 'Buy', '2025-02-15 21:30:47.441457', 'tax purposes');
INSERT INTO public.transactions VALUES (61, 22, 'AAPL', 220.85, 2, 'Buy', '2025-02-15 21:37:50.257089', 'update');
INSERT INTO public.transactions VALUES (43, 21, 'META', 504.54, 3, 'Buy', '2025-02-15 21:29:14.263569', 'test update memo and redirect');
INSERT INTO public.transactions VALUES (41, 19, 'NFLX', 671.21, 2, 'Buy', '2025-02-15 21:28:54.22262', '');
INSERT INTO public.transactions VALUES (45, 23, 'AAL', 10.87, 2, 'Buy', '2025-02-15 21:29:37.130496', '');
INSERT INTO public.transactions VALUES (46, 24, 'MSFT', 404.83, 1, 'Buy', '2025-02-15 21:29:47.693681', '');
INSERT INTO public.transactions VALUES (47, 25, 'MCD', 290.11, 1, 'Buy', '2025-02-15 21:30:01.973036', '');
INSERT INTO public.transactions VALUES (48, 26, 'GME', 24.00, 1, 'Buy', '2025-02-15 21:30:18.700778', '');
INSERT INTO public.transactions VALUES (50, 28, 'AMZN', 172.42, 1, 'Buy', '2025-02-15 21:31:16.720397', '');
INSERT INTO public.transactions VALUES (51, 29, 'AFRM', 38.61, 1, 'Buy', '2025-02-15 21:32:24.086276', '');
INSERT INTO public.transactions VALUES (63, 22, 'AAPL', 221.76, 5, 'Buy', '2025-02-15 21:38:08.88878', '');
INSERT INTO public.transactions VALUES (65, 30, 'BA', 157.89, 1, 'Buy', '2025-02-15 22:23:28.212949', '');


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: xiranlu
--

INSERT INTO public.users VALUES (2, 'tumi', '$2b$12$WS8ctsLCqlpWmBtn5Y0TYebLxjpJOLTdPBoIX6zK9evjDFY/UnRbG', 3058.13);
INSERT INTO public.users VALUES (4, 'tumi3', '$2b$12$s6P4J0EWDGujp5VbG11aDuisilcr9b9nQ1SpyJDXqRzbc0S5XnZWi', 9950.56);
INSERT INTO public.users VALUES (3, 'tumi2', '$2b$12$JnTvvj/kuLOVU79xVE5QoOQ/JUkzMc5K6TL9rqFJrYCDiYClaLzum', 9959.44);


--
-- Name: holdings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: xiranlu
--

SELECT pg_catalog.setval('public.holdings_id_seq', 37, true);


--
-- Name: transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: xiranlu
--

SELECT pg_catalog.setval('public.transactions_id_seq', 90, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: xiranlu
--

SELECT pg_catalog.setval('public.users_id_seq', 4, true);


--
-- Name: holdings holdings_pkey; Type: CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.holdings
    ADD CONSTRAINT holdings_pkey PRIMARY KEY (id);


--
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (id);


--
-- Name: holdings unique_user_symbol; Type: CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.holdings
    ADD CONSTRAINT unique_user_symbol UNIQUE (user_id, symbol);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: holdings holdings_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.holdings
    ADD CONSTRAINT holdings_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: transactions transactions_holding_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: xiranlu
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_holding_id_fkey FOREIGN KEY (holding_id) REFERENCES public.holdings(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

