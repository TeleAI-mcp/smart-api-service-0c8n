#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from . import sessions
from .models import PreparedRequest, Response
from .compat import is_py2
from .utils import (guess_filename, add_dict_to_cookiejar, remove_dict_from_cookiejar,
                    select_cookiejar)

__all__ = ['request', 'get', 'head', 'post', 'patch', 'put', 'delete', 'options']


def request(method, url,
            params=None, data=None, headers=None, cookies=None, files=None,
            auth=None, timeout=None, allow_redirects=True, proxies=None,
            hooks=None, stream=None, verify=None, cert=None, json=None):
    """Constructs and sends a :class:`Request <Request>`.

    :param method: method for the new :class:`Request` object.
    :type method: str

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param params: (optional) Dictionary or bytes to be sent in the query string for the Request.
    :param data: (optional) Dictionary, bytes, or file-like object to send in the body of the Request.
    :param json: (optional) json data to send in the body of the Request.
    :param headers: (optional) Dictionary of HTTP Headers to send with the Request.
    :param cookies: (optional) CookieJar object to send with the Request.
    :param files: (optional) Dictionary of ``'filename': file-like-objects`` for multipart encoding upload.
    :param auth: (optional) Auth tuple or callable to enable Basic/Digest/Custom HTTP Auth.
    :param timeout: (optional) How long to wait for the server to send data
        before giving up, as a float, or a :ref:`(connect timeout, read timeout) <timeouts>` tuple.
    :type timeout: float or tuple

    :param allow_redirects: (optional) Boolean. Enable/disable GET/OPTIONS/POST/PUT/PATCH/DELETE/HEAD redirection. Defaults to True.
    :type allow_redirects: bool

    :param proxies: (optional) Dictionary mapping protocol to the URL of the proxy.
    :param stream: (optional) if False, the response content will be immediately downloaded.
    :param verify: (optional) Boolean, control whether to verify SSL certificates.  Defaults to ``True``.
    :param cert: (optional) if String, path to ssl client cert file (.pem). If Tuple, ('cert', 'key') pair.

    :rtype: requests.Response
    :return: :class:`Response <Response>` object

    :rtype: :class:`Request <Request>`
    :returns: :class:`Request <Request>` object.
    """

    # Create the Request.
    req = Request(
        method=method.upper(),
        url=url,
        headers=headers,
        files=files,
        data=data or {},
        json=json,
        params=params or {},
        cookies=cookies,
        auth=auth,
    )
    return send_request_prep(req)


def send_request_prep(req):
    """Send a given PreparedRequest, returning a Response object."""
    # There's a circular reference through this function.
    # For the benefit of treepy, we need to break it.
    # FIXME: is this still necessary?
    settings = sessions.merge_environment_settings(
        req.url, {}, None, None, None
    )

    # Check if we're given a pre-prepared Request to send.
    if isinstance(req, PreparedRequest):
        p = req
    else:
        p = PreparedRequest()
        p.prepare(
            method=req.method,
            url=req.url,
            headers=req.headers,
            files=req.files,
            data=req.data,
            params=req.params,
            auth=req.auth,
            cookies=req.cookies,
            hooks=req.hooks,
            json=req.json,
        )

    # Gather client config.
    client = sessions.Session()
    settings = client.merge_environment_settings(
        p.url, {}, None, None, None
    )

    # Send the request.
    send_kwargs = {
        'settings': settings,
        'proxies': settings.get('proxies', {}),
        'timeout': settings.get('timeout'),
        'verify': settings.get('verify'),
        'cert': settings.get('cert'),
        'allow_redirects': settings.get('allow_redirects'),
    }
    send_kwargs.update(settings)
    resp = client.send(p, **send_kwargs)

    return resp


def get(url, params=None, **kwargs):
    """Sends a GET request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param params: (optional) Dictionary or bytes to be sent in the query string for the Request.
    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    kwargs.setdefault('allow_redirects', True)
    return request('get', url, params=params, **kwargs)


def options(url, **kwargs):
    """Sends an OPTIONS request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    kwargs.setdefault('allow_redirects', True)
    return request('options', url, **kwargs)


def head(url, **kwargs):
    """Sends a HEAD request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    kwargs.setdefault('allow_redirects', False)
    return request('head', url, **kwargs)


def post(url, data=None, json=None, **kwargs):
    """Sends a POST request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param data: (optional) Dictionary, bytes, or file-like object to send in the body of the Request.
    :param json: (optional) json data to send in the body of the Request.
    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    return request('post', url, data=data, json=json, **kwargs)


def put(url, data=None, **kwargs):
    """Sends a PUT request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param data: (optional) Dictionary, bytes, or file-like object to send in the body of the Request.
    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    return request('put', url, data=data, **kwargs)


def patch(url, data=None, **kwargs):
    """Sends a PATCH request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param data: (optional) Dictionary, bytes, or file-like object to send in the body of the Request.
    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    return request('patch', url, data=data, **kwargs)


def delete(url, **kwargs):
    """Sends a DELETE request. Returns :class:`Response` object.

    :param url: URL for the new :class:`Request` object.
    :type url: str

    :param kwargs: Optional arguments that ``request`` takes.
    :return: :class:`Response` object
    """

    return request('delete', url, **kwargs)
