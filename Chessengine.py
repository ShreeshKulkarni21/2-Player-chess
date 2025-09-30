class GameState():
    def __init__(self):
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        ]
        self.moveFunctions = {
            "p": self.getPawnMoves, "R": self.getRookMoves,
            "N": self.getKnightMoves, "B": self.getBishopMoves,
            "Q": self.getQueenMoves, "K": self.getKingMoves
        }
        self.whiteToMove = True
        self.movelog = []
        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)
        self.inCheck = False
        self.pins = []
        self.checks = []
        self.enPassantPossible = () #coordinates for the square where en passant capture is possible
        self.enPassantPossibleLog = [()] #log of the en passant possible squares
        self.currentCastlingRights = CastleRights(True, True, True, True) #white king side, white queen side, black king side, black queen side
        self.castleRightsLog=[CastleRights(self.currentCastlingRights.wks, self.currentCastlingRights.wqs, self.currentCastlingRights.bks, self.currentCastlingRights.bqs)] #log of the castling rights

    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.movelog.append(move)
        self.whiteToMove = not self.whiteToMove
        if move.pieceMoved == "wK":
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == "bK":
            self.blackKingLocation = (move.endRow, move.endCol)
        #pawn promotion
        if move.pawnPromotion:
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + move.promoteTo #promote to queen
        #en passant
        if move.enPassant:
            self.board[move.startRow][move.endCol] = "--" #remove the pawn that was captured
        #update en passant possible
        self.enPassantPossibleLog.append(self.enPassantPossible) #log the en passant possible square
        if move.pieceMoved[1]=="p" and abs(move.startRow-move.endRow)==2:
            self.enPassantPossible=((move.startRow+move.endRow)//2, move.startCol) #set the en passant square
        else:
            self.enPassantPossible = ()
        #castle move
        if move.castle:
            if move.endCol - move.startCol == 2:    #king side
                self.board[move.endRow][5] = self.board[move.endRow][7]
                self.board[move.endRow][7] = "--"
            else:                                  #queen side
                self.board[move.endRow][3] = self.board[move.endRow][0]
                self.board[move.endRow][0] = "--"
        #update castling rights
        self.updateCastleRights(move)
        self.castleRightsLog.append(CastleRights(self.currentCastlingRights.wks, self.currentCastlingRights.wqs, self.currentCastlingRights.bks, self.currentCastlingRights.bqs)) #log the castling rights


    def undoMove(self):
        if len(self.movelog) != 0:
            move = self.movelog.pop()
            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.whiteToMove = not self.whiteToMove
            if move.pieceMoved == "wK":
                self.whiteKingLocation = (move.startRow, move.startCol)
            elif move.pieceMoved == "bK":
                self.blackKingLocation = (move.startRow, move.startCol)
            #undo en passant
            if move.enPassant:
                self.board[move.endRow][move.endCol] = "--" #remove the pawn that was captured
                self.board[move.startRow][move.endCol] = move.pieceCaptured #put back the pawn that was captured
                self.board[move.startRow][move.startCol] = move.pieceMoved #put back the pawn that was moved
                self.enPassantPossible = self.enPassantPossibleLog.pop() #set the en passant square
            #undo a 2 squares pawn move
            if move.pieceMoved[1]=="p" and abs(move.startRow-move.endRow)==2:
                self.enPassantPossible = ()
            #undo castle move
            if move.castle:
                if move.endCol - move.startCol == 2:
                    self.board[move.endRow][7] = self.board[move.endRow][5]
                    self.board[move.endRow][5] = "--"
                else:
                    self.board[move.endRow][0] = self.board[move.endRow][3]
                    self.board[move.endRow][3] = "--"
            #undo castling rights
            self.castleRightsLog.pop()
            self.currentCastlingRights = self.castleRightsLog[-1] #get the last castling rights
    def updateCastleRights(self, move):
        if move.pieceMoved == "wK":
            self.currentCastlingRights.wks = False
            self.currentCastlingRights.wqs = False
        elif move.pieceMoved == "bK":
            self.currentCastlingRights.bks = False
            self.currentCastlingRights.bqs = False
        elif move.pieceMoved == "wR":
            if move.startRow == 7:
                if move.startCol == 0:
                    self.currentCastlingRights.wqs = False
                elif move.startCol == 7:
                    self.currentCastlingRights.wks = False
        elif move.pieceMoved == "bR":
            if move.startRow == 0:
                if move.startCol == 0:
                    self.currentCastlingRights.bqs = False
                elif move.startCol == 7:
                    self.currentCastlingRights.bks = False
        # if a rook was captured, update castling rights
        if move.pieceCaptured == "wR":
            if move.endRow == 7:
                if move.endCol == 0:
                    self.currentCastlingRights.wqs = False
                elif move.endCol == 7:
                    self.currentCastlingRights.wks = False
        elif move.pieceCaptured == "bR":
            if move.endRow == 0:
                if move.endCol == 0:
                    self.currentCastlingRights.bqs = False
                elif move.endCol == 7:
                    self.currentCastlingRights.bks = False

    def getValidMoves(self):
        tempEnPassantPossible = self.enPassantPossible #preserve the value while getting valid moves
        moves = []
        self.inCheck, self.pins, self.checks = self.checkPinsAndChecks()
        if self.whiteToMove:
            kingRow = self.whiteKingLocation[0]
            kingCol = self.whiteKingLocation[1]
        else:
            kingRow = self.blackKingLocation[0]
            kingCol = self.blackKingLocation[1]
        if self.inCheck:
            if len(self.checks)==1: #no double check
                moves = self.getAllPossibleMoves()
                check = self.checks[0]    #check information
                pieceChecking=self.board[check[0]][check[1]][1] #piece giving check
                validSquares = [] #valid squares to move the king
                if pieceChecking=="N":
                    validSquares= [(check[0], check[1])]
                else:
                    for i in range(1,8):
                        validSquare=((kingRow+check[2]*i, kingCol+check[3]*i))
                        validSquares.append(validSquare)
                        if validSquare[0] == check[0] and validSquare[1] == check[1]: #we have reached the checking piece
                            break
                for i in range(len(moves)-1, -1, -1):      #TRAVERSE THE MOVES IN REVERSE ORDER
                    if moves[i].pieceMoved[1] != "K":
                        if not (moves[i].endRow, moves[i].endCol) in validSquares:
                            moves.remove(moves[i])
                        
            else: #double check, must move the king
                self.getKingMoves(kingRow, kingCol, moves)
        else: #not in check
            tempCastlingRights = CastleRights(self.currentCastlingRights.wks, self.currentCastlingRights.wqs, self.currentCastlingRights.bks, self.currentCastlingRights.bqs) #preserve the castling rights
            moves = self.getAllPossibleMoves()
            if self.whiteToMove:
                self.getCastlingMoves(self.whiteKingLocation[0], self.whiteKingLocation[1], moves, "w")
            else:
                self.getCastlingMoves(self.blackKingLocation[0], self.blackKingLocation[1], moves, "b")
        self.enPassantPossible = tempEnPassantPossible #restore the value
        self.currentCastlingRights = tempCastlingRights #restore the castling rights
        return moves
    def checkPinsAndChecks(self):
        pins = []
        checks = []
        inCheck = False
        if self.whiteToMove:
            enemyColor="b"
            myColor="w"
            startRow = self.whiteKingLocation[0]
            startCol = self.whiteKingLocation[1]
        else:
            enemyColor="w"
            myColor="b"
            startRow = self.blackKingLocation[0]
            startCol = self.blackKingLocation[1]
        #check outward from king in all directions for pins and checks
        directions = ((-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)) #up, down, left, right
        for j in range(len(directions)):
            d = directions[j]
            possiblePin = ()
            for i in range(1,8):
                endRow = startRow + d[0]*i
                endCol = startCol + d[1]*i
                if 0 <= endRow < 8 and 0 <= endCol < 8:
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] == myColor and endPiece[1] != "K": 
                        if possiblePin == ():       #my 1st piece should be pinned
                            possiblePin = (endRow, endCol, d[0], d[1])
                        else: # my 2nd piece, so no pins are there
                            break
                    elif endPiece[0]==enemyColor:
                        piece = endPiece[1]
                        if(piece=="Q" or (piece=="R" and 0<=j<=3) or (piece=="B" and 4<=j<=7) or (piece=="K" and i==1) or \
                           (piece=="p" and i==1 and ((enemyColor=="w" and 6<=j<=7) or (enemyColor=="b" and 4<=j<=5)))):
                            if possiblePin == ():  #no pin and hence check
                                inCheck = True
                                checks.append((endRow, endCol, d[0], d[1]))
                            else: #pin is there
                                pins.append(possiblePin)
                            break
                        else: #enemy piece not giving check
                            break
                else: #out of bounds
                    break
        #check for knight attacks
        knightMoves = ((-2,-1), (-1,-2), (1,-2), (2,-1), (2,1), (1,2), (-1,2), (-2,1)) #L shape moves
        for m in knightMoves:
            endRow = startRow + m[0]
            endCol = startCol + m[1]
            if 0 <= endRow < 8 and 0 <= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] == enemyColor and endPiece[1] == "N":  #enemy knight check
                    inCheck = True
                    checks.append((endRow, endCol, m[0], m[1]))
        return inCheck, pins, checks
    
    def squareUnderAttack(self,r,c):
        self.whiteToMove = not self.whiteToMove #switch to opponent's turn
        oppMoves = self.getAllPossibleMoves()
        self.whiteToMove = not self.whiteToMove #switch back to original turn
        for move in oppMoves:
            if move.endRow == r and move.endCol == c:
                return True
        return False
                                
                        
    def getAllPossibleMoves(self):      #returns all possible moves for the current player
        moves = [] 
        #traverse the board using nested loop
        for r in range(len(self.board)):
            for c in range(len(self.board[r])):
                turn = self.board[r][c][0] #first character of the string on that square on the board
                if (turn == "w" and self.whiteToMove) or (turn == "b" and not self.whiteToMove):
                    piece = self.board[r][c][1] #second character of the string on that square on the board
                    self.moveFunctions[piece](r,c,moves) #call the appropriate move function
        return moves
    def getPawnMoves(self, r, c, moves):
        piecePinned = False
        pinDirection = ()
        for pin in self.pins:
            if pin[0] == r and pin[1] == c:
                piecePinned = True
                pinDirection = (pin[2], pin[3])
                self.pins.remove(pin)
                break

        if self.whiteToMove:
            # move forward 1 square
            if r - 1 >= 0 and self.board[r - 1][c] == "--":
                if not piecePinned or pinDirection == (-1, 0):
                    moves.append(Move((r, c), (r - 1, c), self.board))
                    # move forward 2 squares
                    if r == 6 and self.board[r - 2][c] == "--":
                        moves.append(Move((r, c), (r - 2, c), self.board))
            # captures
            if r - 1 >= 0 and c - 1 >= 0:
                if self.board[r - 1][c - 1][0] == "b":
                    if not piecePinned or pinDirection == (-1, -1):
                        moves.append(Move((r, c), (r - 1, c - 1), self.board))
                elif (r - 1, c - 1) == self.enPassantPossible:
                    moves.append(Move((r, c), (r - 1, c - 1), self.board, enPassantPossible=True))
            if r - 1 >= 0 and c + 1 <= 7:
                if self.board[r - 1][c + 1][0] == "b":
                    if not piecePinned or pinDirection == (-1, 1):
                        moves.append(Move((r, c), (r - 1, c + 1), self.board))
                elif (r - 1, c + 1) == self.enPassantPossible:
                    moves.append(Move((r, c), (r - 1, c + 1), self.board, enPassantPossible=True))

        else:  # black pawn moves
            if r + 1 <= 7 and self.board[r + 1][c] == "--":
                if not piecePinned or pinDirection == (1, 0):
                    moves.append(Move((r, c), (r + 1, c), self.board))
                    if r == 1 and self.board[r + 2][c] == "--":
                        moves.append(Move((r, c), (r + 2, c), self.board))
            # captures
            if r + 1 <= 7 and c - 1 >= 0:
                if self.board[r + 1][c - 1][0] == "w":
                    if not piecePinned or pinDirection == (1, -1):
                        moves.append(Move((r, c), (r + 1, c - 1), self.board))
                elif (r + 1, c - 1) == self.enPassantPossible:
                    moves.append(Move((r, c), (r + 1, c - 1), self.board, enPassantPossible=True))
            if r + 1 <= 7 and c + 1 <= 7:
                if self.board[r + 1][c + 1][0] == "w":
                    if not piecePinned or pinDirection == (1, 1):
                        moves.append(Move((r, c), (r + 1, c + 1), self.board))
                elif (r + 1, c + 1) == self.enPassantPossible:
                    moves.append(Move((r, c), (r + 1, c + 1), self.board, enPassantPossible=True))

    def getRookMoves(self,r,c,moves):
        piecePinned = False
        pinDirection = ()
        for pin in self.pins:
            if pin[0] == r and pin[1] == c:
                piecePinned = True
                pinDirection = (pin[2], pin[3])
                self.pins.remove(pin) #remove the pin from the list
                break
        directions = ((-1,0), (1,0), (0,-1), (0,1)) #up, down, left, right
        myColor = "w" if self.whiteToMove else "b"
        for d in directions:
            for i in range(1,8):
                endRow = r + d[0]*i
                endCol = c + d[1]*i
                if 0 <= endRow < 8 and 0 <= endCol < 8: #should be within the board
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] != myColor:
                        if not piecePinned or pinDirection == (-d[0], -d[1]) or pinDirection == (d[0], d[1]):
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                    else:
                        break 
                else: 
                    break

                    
    def getKnightMoves(self,r,c,moves):
        piecePinned = False
        pinDirection = ()
        for pin in self.pins:
            if pin[0] == r and pin[1] == c:
                piecePinned = True
                pinDirection = (pin[2], pin[3])
                self.pins.remove(pin) #remove the pin from the list
                break
        directions = ((-2,-1), (-1,-2), (1,-2), (2,-1), (2,1), (1,2), (-1,2), (-2,1)) #L shape moves
        myColor = "w" if self.whiteToMove else "b"
        for d in directions:
            endRow = r + d[0]
            endCol = c + d[1]
            if 0 <= endRow <8 and 0 <= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != myColor:
                    if not piecePinned:                  
                        moves.append(Move((r,c),(endRow,endCol),self.board))
        
    def getBishopMoves(self,r,c,moves):
        piecePinned = False
        pinDirection = ()
        for pin in self.pins:
            if pin[0] == r and pin[1] == c:
                piecePinned = True
                pinDirection = (pin[2], pin[3])
                self.pins.remove(pin) #remove the pin from the list
                break
        directions = ((-1,-1), (-1,1), (1,-1), (1,1)) #up, down, left, right
        myColor = "w" if self.whiteToMove else "b"
        for d in directions:
            for i in range(1,8):
                endRow = r + d[0]*i
                endCol = c + d[1]*i
                if 0 <= endRow < 8 and 0 <= endCol < 8: #should be within the board
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] != myColor:
                        if not piecePinned or pinDirection == (-d[0], -d[1]) or pinDirection == (d[0], d[1]):
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                    else:
                        break
                else: 
                    break

    def getQueenMoves(self,r,c,moves):
        piecePinned = False
        pinDirection = ()
        for pin in self.pins:
            if pin[0] == r and pin[1] == c:
                piecePinned = True
                pinDirection = (pin[2], pin[3])
                self.pins.remove(pin) #remove the pin from the list
                break
        directions = ((-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)) #up, down, left, right
        myColor = "w" if self.whiteToMove else "b"
        for d in directions:
            for i in range(1,8):
                endRow = r + d[0]*i
                endCol = c + d[1]*i
                if 0 <= endRow < 8 and 0 <= endCol < 8: #should be within the board
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] != myColor:
                        if not piecePinned or pinDirection == (-d[0], -d[1]) or pinDirection == (d[0], d[1]):
                            moves.append(Move((r,c),(endRow,endCol),self.board))
                    else:
                        break
                else: 
                    break

    def getKingMoves(self,r,c,moves):
        directions = ((-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)) #up, down, left, right
        myColor = "w" if self.whiteToMove else "b"
        for d in directions:
            
            endRow = r + d[0]
            endCol = c + d[1]
            if 0 <= endRow < 8 and 0 <= endCol < 8: #should be within the board
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != myColor:
                    if myColor == "w":
                        self.whiteKingLocation = (endRow, endCol)
                    else:
                        self.blackKingLocation = (endRow, endCol)
                    inCheck, pins, checks = self.checkPinsAndChecks()
                    if not inCheck:
                        moves.append(Move((r,c),(endRow,endCol),self.board))
                    if myColor == "w":
                        self.whiteKingLocation = (r, c)     # reset the king location
                    if myColor == "b":
                        self.blackKingLocation = (r, c)
                else:
                    break
            else: 
                break
    def getCastlingMoves(self,r,c,moves,myColor):
        if self.squareUnderAttack(r,c): #king is under attack
            return #no castling possible
        if (self.whiteToMove and self.currentCastlingRights.wks) or (not self.whiteToMove and self.currentCastlingRights.bks):
            self.getKingSideCastleMoves(r,c,moves,myColor)  
        if (self.whiteToMove and self.currentCastlingRights.wqs) or (not self.whiteToMove and self.currentCastlingRights.bqs):
            self.getQueenSideCastleMoves(r,c,moves,myColor)
    def getKingSideCastleMoves(self,r,c,moves,myColor):
        if self.board[r][c+1] == "--" and self.board[r][c+2] == "--": #check if the squares are empty
            if self.board[r][c+3] == myColor+"R":  # check that rook is present
                if not self.squareUnderAttack(r,c+1) and not self.squareUnderAttack(r,c+2): #check if the squares are not under attack
                    moves.append(Move((r,c),(r,c+2),self.board, castle=True))
    def getQueenSideCastleMoves(self,r,c,moves,myColor):
        if self.board[r][c-1] == "--" and self.board[r][c-2] == "--" and self.board[r][c-3] == "--": #check if the squares are empty
            if self.board[r][c-4] == myColor+"R":
                if not self.squareUnderAttack(r,c-1) and not self.squareUnderAttack(r,c-2): #check if the squares are not under attack
                    moves.append(Move((r,c),(r,c-2),self.board, castle=True))
class CastleRights():
    def __init__(self, wks, wqs, bks, bqs):
        self.wks = wks #white king side
        self.wqs = wqs #white queen side
        self.bks = bks #black king side
        self.bqs = bqs #black queen side
        



class Move():
    rankstoRows = {"1":7, "2":6, "3":5, "4":4, "5":3, "6":2, "7":1, "8":0,}
   # rowstoRanks = {"7":1, "6":2, "5":3, "4":4, "3":5, "2":6, "1":7, "0":8,}
    rowstoRanks = {v:k for k, v in rankstoRows.items()} #reverse mapping
    filestoCols = {"a":0, "b":1, "c":2, "d":3, "e":4, "f":5, "g":6, "h":7}
    colstoFiles = {v:k for k, v in filestoCols.items()} #reverse mapping
    def __init__(self,startSq, endSq, board, enPassantPossible = False, castle = False):
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]
        #pawn promotion
        self.pawnPromotion = False
        if(self.pieceMoved=="wp" and self.endRow == 0) or (self.pieceMoved=="bp" and self.endRow == 7):
            self.pawnPromotion = True
            self.promoteTo ="Q" #default promotion to queen
        #en passant
        self.enPassant = enPassantPossible
        if self.enPassant:
            self.pieceCaptured = "wp" if self.pieceMoved == "bp" else "bp"
        self.moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol
        #castling
        self.castle = castle
       # print(self.moveID)
        #override the equals method to compare two move objects
    def __eq__(self, other):
        if isinstance(other, Move): #check if other is an instance of Move class
            return self.moveID == other.moveID
        return
    def getRankFile(self,r,c):
        return self.colstoFiles[c] + self.rowstoRanks[r]        #concatenated stringlike "e4"
    def getNotation(self):
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)
        #returns the notation of the move like e2e4