import aiohttp
import pytest

from cryptofeed.connection import HTTPAsyncConn, HTTPPoll


@pytest.mark.unit
@pytest.mark.parametrize('mode', ['default', 'system', 'async'])
async def test_dns_resolver_lifecycle(mode):
    conn = HTTPAsyncConn('TEST', dns={'resolver': mode})
    try:
        await conn._open()
        assert conn.is_open
        if mode == 'system':
            assert isinstance(conn._resolver, aiohttp.ThreadedResolver)
        elif mode == 'async':
            assert isinstance(conn._resolver, aiohttp.AsyncResolver)
        else:
            assert conn._resolver is None
    finally:
        await conn.close()
    assert not conn.is_open
    assert conn._resolver is None
    await conn.close()


@pytest.mark.unit
@pytest.mark.parametrize('dns', [{'resolver': 'bad'}, {'resolver': 'system', 'nameservers': ['1.1.1.1']}, {'resolver': 'async', 'nameservers': '1.1.1.1'}])
async def test_invalid_dns(dns):
    conn = HTTPAsyncConn('TEST', dns=dns)
    with pytest.raises(ValueError):
        await conn._open()
    assert not conn.is_open


@pytest.mark.unit
async def test_poll_dns():
    conn = HTTPPoll('https://example.com', 'TEST', dns={'resolver': 'system'})
    try:
        await conn._open()
        assert isinstance(conn._resolver, aiohttp.ThreadedResolver)
    finally:
        await conn.close()
