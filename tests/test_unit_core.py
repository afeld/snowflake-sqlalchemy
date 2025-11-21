#
# Copyright (c) 2012-2023 Snowflake Computing Inc. All rights reserved.
#

from sqlalchemy.engine.url import URL

from snowflake.sqlalchemy import base


def test_create_connect_args():
    sfdialect = base.dialect()

    test_data = [
        (
            # 0: full host name and no account
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount.snowflakecomputing.com",
                query={},
            ),
            {
                "autocommit": False,
                "host": "testaccount.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
            },
        ),
        (
            # 1: account name only
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount",
                query={},
            ),
            {
                "autocommit": False,
                "host": "testaccount.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
                "port": "443",
                "account": "testaccount",
            },
        ),
        (
            # 2: account name including region
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount.eu-central-1",
                query={},
            ),
            {
                "autocommit": False,
                "host": "testaccount.eu-central-1.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
                "port": "443",
                "account": "testaccount",
            },
        ),
        (
            # 3: full host including region
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount.eu-central-1.snowflakecomputing.com",
                query={},
            ),
            {
                "autocommit": False,
                "host": "testaccount.eu-central-1.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
            },
        ),
        (
            # 4: full host including region and account
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount.eu-central-1.snowflakecomputing.com",
                query={"account": "testaccount"},
            ),
            {
                "autocommit": False,
                "host": "testaccount.eu-central-1.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
                "account": "testaccount",
            },
        ),
        (
            # 5: full host including region and account including region
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount.eu-central-1.snowflakecomputing.com",
                query={"account": "testaccount.eu-central-1"},
            ),
            {
                "autocommit": False,
                "host": "testaccount.eu-central-1.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
                "account": "testaccount.eu-central-1",
            },
        ),
        (
            # 6: full host including region and account including region
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="snowflake.reg.local",
                port="8082",
                query={"account": "testaccount"},
            ),
            {
                "autocommit": False,
                "host": "snowflake.reg.local",
                "password": "testpassword",
                "user": "testuser",
                "port": 8082,
                "account": "testaccount",
            },
        ),
        (
            # 7: Global URL
            URL.create(
                "snowflake",
                username="testuser",
                password="testpassword",
                host="testaccount-hso894gsiuafdhsaj935.global",
            ),
            {
                "autocommit": False,
                "host": "testaccount-hso894gsiuafdhsaj935.global.snowflakecomputing.com",
                "password": "testpassword",
                "user": "testuser",
                "port": "443",
                "account": "testaccount",
            },
        ),
    ]

    for idx, ts in enumerate(test_data):
        _, opts = sfdialect.create_connect_args(ts[0])
        assert opts == ts[1], f"Failed: {idx}: {ts[0]}"


def test_denormalize_quote_join():
    sfdialect = base.dialect()

    test_data = [
        (["abc", "cde"], "abc.cde"),
        (["abc.cde", "def"], "abc.cde.def"),
        (['"Abc".cde', "def"], '"Abc".cde.def'),
        (['"Abc".cde', '"dEf"'], '"Abc".cde."dEf"'),
    ]
    for ts in test_data:
        assert sfdialect._denormalize_quote_join(*ts[0]) == ts[1]


def test_connection_name_via_url_query_parameter():
    """Test that connection_name can be passed as a URL query parameter."""
    sfdialect = base.dialect()

    url = URL.create(
        "snowflake",
        username="testuser",
        password="testpassword",
        host="testaccount",
        query={"connection_name": "my_connection"},
    )

    _, opts = sfdialect.create_connect_args(url)

    assert "connection_name" in opts
    assert opts["connection_name"] == "my_connection"


def test_connection_name_with_other_parameters():
    """Test that connection_name works alongside other connection parameters."""
    sfdialect = base.dialect()

    url = URL.create(
        "snowflake",
        username="testuser",
        password="testpassword",
        host="testaccount",
        database="testdb",
        query={
            "connection_name": "my_connection",
            "warehouse": "test_warehouse",
            "role": "test_role",
        },
    )

    _, opts = sfdialect.create_connect_args(url)

    # Verify all parameters are present
    assert opts["connection_name"] == "my_connection"
    assert opts["warehouse"] == "test_warehouse"
    assert opts["role"] == "test_role"
    assert opts["database"] == "testdb"


def test_connection_name_not_required():
    """Test that connection_name is optional and connections work without it."""
    sfdialect = base.dialect()

    url = URL.create(
        "snowflake",
        username="testuser",
        password="testpassword",
        host="testaccount",
    )

    _, opts = sfdialect.create_connect_args(url)

    # connection_name should not be present if not specified
    assert "connection_name" not in opts


def test_connection_name_without_credentials():
    """Test that connection_name works without username/password.

    When using connection_name, credentials can be omitted since they are
    stored in the TOML configuration file referenced by connection_name.
    """
    sfdialect = base.dialect()

    url = URL.create(
        "snowflake",
        host="testaccount",
        query={"connection_name": "my_connection"},
    )

    _, opts = sfdialect.create_connect_args(url)

    # Verify connection_name is present
    assert "connection_name" in opts
    assert opts["connection_name"] == "my_connection"

    # Verify username and password are not required
    assert "user" not in opts
    assert "password" not in opts


def test_connection_name_only():
    """Test that connection_name can be the sole parameter.

    When using connection_name, all connection details (including account,
    credentials, etc.) come from the TOML configuration file.
    """
    sfdialect = base.dialect()

    url = URL.create(
        "snowflake",
        query={"connection_name": "my_connection"},
    )

    _, opts = sfdialect.create_connect_args(url)

    # Verify connection_name is present and is the only meaningful parameter
    assert "connection_name" in opts
    assert opts["connection_name"] == "my_connection"

    # Only autocommit and connection_name should be set
    assert opts["autocommit"] is False
    assert "user" not in opts
    assert "password" not in opts
    assert "host" not in opts or opts.get("host") == ""


def test_connections_file_path_conversion():
    """Test that connections_file_path is converted to Path object.

    The Snowflake connector expects connections_file_path to be a
    pathlib.Path object, not a string.
    """
    from pathlib import Path

    sfdialect = base.dialect()

    url = URL.create(
        "snowflake",
        query={
            "connection_name": "my_connection",
            "connections_file_path": "/path/to/connections.toml",
        },
    )

    _, opts = sfdialect.create_connect_args(url)

    # Verify connections_file_path is converted to Path
    assert "connections_file_path" in opts
    assert isinstance(opts["connections_file_path"], Path)
    assert str(opts["connections_file_path"]) == "/path/to/connections.toml"

    # connection_name should also be present
    assert "connection_name" in opts
    assert opts["connection_name"] == "my_connection"
