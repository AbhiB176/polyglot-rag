import sys
import os

# Add project root to sys.path to allow imports from backend
sys.path.append(os.getcwd())

from backend.vector_store import add_documents

# ── Sample Documentation Data ────────────────────────────────────────────────

PYTHON_DOCS = [
    """
    Requests: HTTP for Humans
    Requests is an elegant and simple HTTP library for Python, built for human beings.
    
    Basic Usage:
    >>> import requests
    >>> r = requests.get('https://api.github.com/events')
    >>> r.status_code
    200
    >>> r.json()
    [{...}]
    
    Passing Parameters In URLs:
    You often want to send some sort of data in the URL's query string. If you were constructing the URL by hand, this data would be given as key/value pairs in the URL after a question mark, e.g. httpbin.org/get?key=val. Requests allows you to provide these arguments as a dictionary of strings, using the params keyword argument.
    >>> payload = {'key1': 'value1', 'key2': 'value2'}
    >>> r = requests.get('https://httpbin.org/get', params=payload)
    >>> print(r.url)
    https://httpbin.org/get?key1=value1&key2=value2
    """,
    """
    Requests: Custom Headers
    If you'd like to add HTTP headers to a request, simply pass in a dict to the headers parameter.
    
    >>> url = 'https://api.github.com/some/endpoint'
    >>> headers = {'user-agent': 'my-app/0.0.1'}
    >>> r = requests.get(url, headers=headers)
    
    Note: Custom headers are given less precedence than more specific sources of information. For instance:
    * Authorization headers set with headers= will be overridden if credentials= is specified in .netrc, which in turn will be overridden by the auth= parameter.
    * Authorization headers will be removed if you get redirected off-host.
    * Proxy-Authorization headers will be overridden by proxy credentials provided in the URL.
    * Content-Length headers will be overridden when we can determine the length of the content.
    """
]

JAVA_DOCS = [
    """
    java.lang.String
    The String class represents character strings. All string literals in Java programs, such as "abc", are implemented as instances of this class.
    Strings are constant; their values cannot be changed after they are created. String buffers support mutable strings. Because String objects are immutable they can be shared.
    
    Examples:
    String str = "abc";
    char data[] = {'a', 'b', 'c'};
    String str = new String(data);
    
    System.out.println("abc");
    String cde = "cde";
    System.out.println("abc" + cde);
    String c = "abc".substring(2,3);
    String d = cde.substring(1, 2);
    """,
    """
    java.util.ArrayList
    Resizable-array implementation of the List interface. Implements all optional list operations, and permits all elements, including null. In addition to implementing the List interface, this class provides methods to manipulate the size of the array that is used internally to store the list. (This class is roughly equivalent to Vector, except that it is unsynchronized.)
    
    The size, isEmpty, get, set, iterator, and listIterator operations run in constant time. The add operation runs in amortized constant time, that is, adding n elements requires O(n) time. All of the other operations run in linear time (roughly speaking). The constant factor is low compared to that for the LinkedList implementation.
    
    Example:
    ArrayList<String> list = new ArrayList<String>();
    list.add("Item 1");
    list.add("Item 2");
    String item = list.get(0);
    """
]

JS_DOCS = [
    """
    Array.prototype.map()
    The map() method creates a new array populated with the results of calling a provided function on every element in the calling array.
    
    Syntax:
    map(callbackFn)
    map(callbackFn, thisArg)
    
    Parameters:
    callbackFn: A function to execute for each element in the array. Its return value is added as a single element in the new array. The function is called with the following arguments:
      element: The current element being processed in the array.
      index: The index of the current element being processed in the array.
      array: The array map() was called upon.
    thisArg (Optional): A value to use as this when executing callbackFn.
    
    Return value:
    A new array with each element being the result of the callback function.
    
    Example:
    const array1 = [1, 4, 9, 16];
    // Pass a function to map
    const map1 = array1.map((x) => x * 2);
    console.log(map1);
    // Expected output: Array [2, 8, 18, 32]
    """,
    """
    Promise
    The Promise object represents the eventual completion (or failure) of an asynchronous operation and its resulting value.
    
    A Promise is in one of these states:
    - pending: initial state, neither fulfilled nor rejected.
    - fulfilled: meaning that the operation was completed successfully.
    - rejected: meaning that the operation failed.
    
    Methods:
    Promise.all()
    Takes an iterable of promises as input and returns a single Promise. This returned promise fulfills when all of the input's promises fulfill (including when an empty iterable is passed), with an array of the fulfillment values. It rejects when any of the input's promises rejects, with this first rejection reason.
    
    Promise.resolve()
    Returns a Promise object that is resolved with a given value. If the value is a promise, that promise is returned; if the value is a thenable (i.e. has a "then" method), the returned promise will "follow" that thenable, adopting its eventual state; otherwise the returned promise will be fulfilled with the value.
    """
]

def main():
    print("Starting data ingestion...")
    
    print(f"Adding {len(PYTHON_DOCS)} Python documents...")
    add_documents("python_docs", PYTHON_DOCS)
    
    print(f"Adding {len(JAVA_DOCS)} Java documents...")
    add_documents("java_docs", JAVA_DOCS)
    
    print(f"Adding {len(JS_DOCS)} JavaScript documents...")
    add_documents("js_docs", JS_DOCS)
    
    print("Ingestion complete!")

if __name__ == "__main__":
    main()
