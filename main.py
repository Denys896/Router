class FrameworksName:
    def __init__(self):
        self.routes = {'GET': {}, 'POST': {}}
    
    def __call__(self, environ, start_response):
        #Extract HTTP methods
        method = environ['REQUEST_METHOD']
        path = environ['PATH_INFO']
        #Find handler function and parameters from the path
        handler, params = self.find_route(method, path)
         #If a handler was found
        if handler:
            #Call handler function with extracted parameters
            response = handler(**params) #Unpack the dictionary
            start_response('200 OK', [('Content-Type', 'text/plain')])
            return [response.encode()]#Ret as bytes for WSGI
        else:
            start_response('404 Not Found', [('Content-Type', 'text/plain')])
            return [b'404 Not Found']
    #Check for path matches without params
    def find_route(self, method, path):
        if method not in self.routes:
            return None, {}
            
        if path in self.routes[method]:
            return self.routes[method][path], {}
        #Split path for param matching
        path_parts = path.split('/')
        #Check all routs for method
        for pattern, handler in self.routes[method].items():
            if '<' not in pattern: #Skip if no params
                continue
               #Split the route pattern
            pattern_parts = pattern.split('/')
            #Check if number of path segments matches
            if len(pattern_parts) != len(path_parts):
                continue
            #Dict for extracted params    
            params = {}
            #Flag to show that all segm matched
            match = True
            #Compare each segment of pattern and path
            for i in range(len(pattern_parts)):
                pattern_part = pattern_parts[i]
                path_part = path_parts[i]
                #If segment is a parameter
                if pattern_part.startswith('<') and pattern_part.endswith('>'): 
                    param_name = pattern_part[1:-1]#extract
                    params[param_name] = path_part#and store
                elif pattern_part != path_part: #No match = mark and break loop
                    match = False
                    break
            #If all segments matched return handler and extracted params
            if match:
                return handler, params
        
        return None, {}
    
    def get(self, path): #Decorator for GET
        def decorator(handler):  #Inner function that takes handler function
            self.routes['GET'][path] = handler #Register the handler
            return handler
        return decorator
    
    def post(self, path): #Decorator for POST
        def decorator(handler):
            self.routes['POST'][path] = handler
            return handler
        return decorator

app = FrameworksName()
#Register GET route for /hello
@app.get('/hello')
def hello():
    return "Hello, world!"
#Register POST route for /echo
@app.post('/echo')
def echo():
    return "Post received"
#Register GET route with parameter for book ID
@app.get('/book/<id>')
def book(id):
    return f"Book ID is {id}"

#Register GET route with parameter for usernames
@app.get('/user/<username>')
def user(username):
    return f"Welcome, {username}"
#Register GET route with multiple params
@app.get('/book/<id>/page/<number>/paragraph/<section>')
def book_details(id, number, section):
    return f"Book ID: {id}, Page Number: {number}, Paragraph: {section}"

#Invoke-WebRequest -Uri http://localhost:8000/echo -Method POST
#curl http://localhost:8000/hello
#curl http://localhost:8000/book/123
#curl http://localhost:8000/user/alice
#curl http://localhost:8000/book/3/page/10/paragraph/Intro