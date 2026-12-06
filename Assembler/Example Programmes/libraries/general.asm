function umultiply:		# takes in values on a0 (A) and a1 (B), returns on a6 (lower) and a7 (higher)
	# initialisation
	addi a6 r0 0		# clears register a6 (lower 32 bits)
	addi a7 r0 0		# clears register a7 (higher 32 bits)
	addi t2 r0 32		# sets register t2 to 32 (loop counter)
	
	umultiply_step1:
	andi t0 a1 1		# carry = b & 1 (test LSB of a1)
	beq t0 r0 /umultiply_step2
	
	add t1 a7 a0		# temp = high + inputA
	sltu t0 t1 a7		# carry = 1 if temp < high
	addi a7 t1 0		# high = temp
	
	umultiply_step2:
	andi t1 a7 1		# temp = high & 1
	slli t1 t1 31		# temp = temp << 31
	slri a6 a6 1		# low = low >> 1
	or a6 a6 t1			# low = low | temp (insert bit 0 of high into bit 31 of low)
	
	slli t0 t0 31		# carry = carry << 31
	slri a7 a7 1		# high = high >> 1
	or a7 a7 t0			# high = high | carry
	
	slri a1 a1 1		# input b = input b >> 1
	subi t2 t2 1		# count = count - 1
	bneq t2 r0 /umultiply_step1
return

function udivide:		# takes in values on a0 and a1, returns on a0
	
return